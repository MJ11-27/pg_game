import json
import random
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.db.models import Q, Count
from .models import MythQuestion, PlayerSession, AnswerRecord, Recipe, FoodWish, FoodGuide

# 1. 首頁：三大功能卡片 + 孕期飲食速查小幫手
def index(request):
    keyword = request.GET.get('q', '').strip()
    category = request.GET.get('cat', '').strip()
    search_results = None

    if keyword or category:
        results = []

        # A. 搜尋遊戲題庫 (MythQuestion)
        qs = MythQuestion.objects.all()
        if keyword:
            qs = qs.filter(
                Q(title__icontains=keyword) |
                Q(content__icontains=keyword) |
                Q(explanation__icontains=keyword)
            )
        if category == 'safe':
            qs = qs.filter(stage=1, is_correct_choice=True)
        elif category == 'avoid':
            qs = qs.filter(stage=1, is_correct_choice=False)
        elif category == 'myth':
            qs = qs.filter(stage=2)
        elif category == 'pick':
            qs = MythQuestion.objects.none()

        for item in qs:
            if item.stage == 1 and item.is_correct_choice:
                badge_type = 'safe'
            elif item.stage == 1 and not item.is_correct_choice:
                badge_type = 'avoid'
            else:
                badge_type = 'myth'
            results.append({
                'title': item.title,
                'badge_type': badge_type,
                'explanation': item.explanation,
                'how_to_pick': '',
            })

        # B. 搜尋速查補充庫 (FoodGuide)
        if category != 'myth':
            fg = FoodGuide.objects.all()
            if keyword:
                fg = fg.filter(
                    Q(name__icontains=keyword) |
                    Q(explanation__icontains=keyword) |
                    Q(how_to_pick__icontains=keyword)
                )
            if category in ['safe', 'avoid', 'pick']:
                fg = fg.filter(category=category)

            for item in fg:
                results.append({
                    'title': item.name,
                    'badge_type': item.category,
                    'explanation': item.explanation,
                    'how_to_pick': item.how_to_pick,
                })

        search_results = results

    return render(request, 'game/index.html', {
        'search_results': search_results,
        'keyword': keyword,
        'category': category,
    })

# 2. 各關卡專屬大廳（顯示開始按鈕 + 該關卡專屬排行榜）
def stage_lobby(request, stage_num):
    if stage_num not in [1, 2]:
        return redirect('index')

    if request.method == 'POST':
        nickname = request.POST.get('nickname') or '新手媽咪'
        session = PlayerSession.objects.create(nickname=nickname)
        request.session['player_session_id'] = session.id
        return redirect('stage_play', stage_num=stage_num)

    # 計算該關卡答對題數並換算成分數（每題 10 分），列出有玩過該關卡的前 10 名
    sessions = (
        PlayerSession.objects
        .filter(records__question__stage=stage_num)
        .annotate(
            right_count=Count('records', filter=Q(records__question__stage=stage_num, records__is_right=True))
        )
        .distinct()
    )
    leaderboard = sorted(
        [{'nickname': s.nickname, 'stage_score': s.right_count * 10, 'created_at': s.created_at} for s in sessions],
        key=lambda x: (x['stage_score'], x['created_at']),
        reverse=True
    )[:10]

    stage_info = {
        1: {
            'icon': '🛒',
            'title': '第一關：孕媽咪採買趣',
            'desc': '逛超市不知道哪些食材能吃？將食物拖曳或點擊放進「購物車」或「垃圾桶」，每次隨機挑戰 5 題！',
        },
        2: {
            'icon': '💬',
            'title': '第二關：長輩假訊息大破解',
            'desc': '家庭群組又傳來孕期偏方了嗎？幫媽咪判斷長輩說的是真是假，每次隨機挑戰 5 題！',
        }
    }[stage_num]

    return render(request, 'game/lobby.html', {
        'stage_num': stage_num,
        'stage_info': stage_info,
        'leaderboard': leaderboard,
    })

# 3. 遊戲關卡頁面（每關隨機抽 5 題，答完直接進結算頁）
def stage_play(request, stage_num):
    session_id = request.session.get('player_session_id')
    if not session_id:
        return redirect('stage_lobby', stage_num=stage_num)
    
    session = get_object_or_404(PlayerSession, id=session_id)
    
    QUESTIONS_PER_STAGE = 5
    all_stage_count = MythQuestion.objects.filter(stage=stage_num).count()
    total_questions = min(QUESTIONS_PER_STAGE, all_stage_count)
    
    answered_ids = list(
        AnswerRecord.objects.filter(
            session=session,
            question__stage=stage_num
        ).values_list('question_id', flat=True)
    )
    
    needed_count = total_questions - len(answered_ids)
    
    # 該關卡答滿 5 題後，直接進入結算畫面
    if needed_count <= 0:
        return redirect('result_page')
            
    remaining_pool = list(
        MythQuestion.objects.filter(stage=stage_num).exclude(id__in=answered_ids)
    )
    random.shuffle(remaining_pool)
    selected_questions = remaining_pool[:needed_count]
    
    questions_data = []
    for q in selected_questions:
        questions_data.append({
            'id': q.id,
            'title': q.title,
            'content': q.content,
            'image': q.food_image.url if q.food_image else ''
        })
        
    template_name = 'game/stage1.html' if stage_num == 1 else 'game/stage2.html'
    return render(request, template_name, {
        'session': session,
        'questions_data': questions_data,
        'total_questions': total_questions,
        'answered_count': len(answered_ids),
        'stage_num': stage_num
    })

# 3. 前端送出答案的 API (拖曳放開或點選 O/X 時呼叫)
@require_POST
def check_answer_api(request):
    data = json.loads(request.body)
    question_id = data.get('question_id')
    user_choice = bool(data.get('user_choice'))

    session_id = request.session.get('player_session_id')
    session = get_object_or_404(PlayerSession, id=session_id)
    question = get_object_or_404(MythQuestion, id=question_id)

    is_right = (user_choice == question.is_correct_choice)

    # 避免重複計分：若該場次還沒答過這題才建立紀錄並加分
    record, created = AnswerRecord.objects.get_or_create(
        session=session,
        question=question,
        defaults={'user_answer': user_choice, 'is_right': is_right}
    )
    if created and is_right:
        session.score += 10
        session.save()

    return JsonResponse({
        'status': 'ok',
        'is_right': is_right,
        'explanation': question.explanation,
        'new_score': session.score,
    })

# 4. 結算與作答回顧頁面 (Read)
def result_page(request):
    session_id = request.session.get('player_session_id')
    session = get_object_or_404(PlayerSession, id=session_id)
    
    # 分別撈出第一關與第二關的作答明細
    stage1_records = session.records.select_related('question').filter(question__stage=1)
    stage2_records = session.records.select_related('question').filter(question__stage=2)
    
    return render(request, 'game/result.html', {
        'session': session,
        'stage1_records': stage1_records,
        'stage2_records': stage2_records,
    })

# 5. 修改玩家暱稱 (Update - 方便 Demo 展示修改功能)
@require_POST
def update_nickname(request, session_id):
    session = get_object_or_404(PlayerSession, id=session_id)
    new_name = request.POST.get('nickname')
    if new_name:
        session.nickname = new_name
        session.save()
    return redirect('result_page')

# 6. 刪除單筆作答紀錄或場次 (Delete - 方便 Demo 展示刪除功能)
@require_POST
def delete_session(request, session_id):
    session = get_object_or_404(PlayerSession, id=session_id)
    session.delete()
    return redirect('index')

# 7. 請你跟我這樣吃（孕期食譜專區）
def recipe_list(request):
    selected_trimester = request.GET.get('trimester', 'T1')
    keyword = request.GET.get('q', '').strip()

    recipes = Recipe.objects.all()
    if keyword:
        recipes = recipes.filter(
            Q(title__icontains=keyword) |
            Q(ingredients__icontains=keyword) |
            Q(description__icontains=keyword)
        )
        selected_trimester = 'SEARCH'
    elif selected_trimester == 'ALL':
        recipes = recipes.filter(trimester='ALL')
    elif selected_trimester in ['T1', 'T2', 'T3']:
        # 在初/中/後期分頁中，除了該期專屬食譜，也一併顯示「前中後皆可」的料理
        recipes = recipes.filter(trimester__in=[selected_trimester, 'ALL'])

    stage_guides = {
        'T1': {
            'title': '懷孕初期（未滿 13 週）',
            'focus': '葉酸、蛋白質、鐵、碘、維生素 B12，清淡飲食',
            'note': '懷孕初期容易出現孕吐、噁心及食慾不佳，料理以清淡、容易入口為主。（以下亦包含前中後皆可料理）'
        },
        'T2': {
            'title': '懷孕中期（13～未滿 29 週）',
            'focus': '蛋白質、鈣質、DHA、維生素 D',
            'note': '胎兒加速成長階段，著重骨骼發育與大腦神經系統所需營養。（以下亦包含前中後皆可料理）'
        },
        'T3': {
            'title': '懷孕後期（29 週以上）',
            'focus': '鐵質、維生素 C、鈣質、膳食纖維',
            'note': '著重鐵質與膳食纖維補充，同時預防便祕、水腫及腸胃脹氣。（以下亦包含前中後皆可料理）'
        },
        'ALL': {
            'title': '前中後皆可（全孕期適用）',
            'focus': '均衡飲食、優質蛋白與原型食材',
            'note': '這些溫和營養的料理在懷孕初、中、後期都可以安心享用！'
        },
        'SEARCH': {
            'title': f'「{keyword}」的相關食譜搜尋結果',
            'focus': '跨全孕期（初期／中期／後期）食材與料理檢索',
            'note': '以下為符合關鍵字的推薦料理，實際食用份量仍建議依個人孕期狀況與產檢醫師評估調整。'
        }
    }

    return render(request, 'game/recipes.html', {
        'recipes': recipes,
        'selected_trimester': selected_trimester,
        'keyword': keyword,
        'guide': stage_guides.get(selected_trimester, stage_guides['T1']),
    })

# 8. 接收孕媽咪「找不到食材」的許願推薦 API
@require_POST
def submit_wish_api(request):
    data = json.loads(request.body)
    keyword = data.get('keyword', '').strip()
    source = data.get('source', 'search')

    if not keyword:
        return JsonResponse({'status': 'error', 'message': '關鍵字不能為空'}, status=400)

    wish, created = FoodWish.objects.get_or_create(
        keyword=keyword,
        source=source,
        is_resolved=False,
        defaults={'wish_count': 1}
    )
    if not created:
        wish.wish_count += 1
        wish.save()

    return JsonResponse({
        'status': 'ok',
        'keyword': wish.keyword,
        'wish_count': wish.wish_count
    })

# 9. 專業衛教資料來源頁面
def references(request):
    return render(request, 'game/references.html')