from django.db import models

class MythQuestion(models.Model):
    STAGE_CHOICES = [
        (1, '第一關：孕媽咪採買趣（拖曳題）'),
        (2, '第二關：長輩假訊息大破解（是非題）'),
    ]
    TRIMESTER_CHOICES = [
        ('ALL', '全孕期通用'),
        ('T1', '懷孕初期'),
        ('T2', '懷孕中期'),
        ('T3', '懷孕後期'),
    ]

    stage = models.IntegerField(choices=STAGE_CHOICES, verbose_name="關卡類型")
    trimester = models.CharField(max_length=10, choices=TRIMESTER_CHOICES, default='ALL', verbose_name="適用孕期")
    title = models.CharField(max_length=100, verbose_name="題目名稱/食物名稱")
    content = models.TextField(blank=True, verbose_name="長輩訊息內容（第一關可留空）")
    food_image = models.ImageField(upload_to='foods/', blank=True, null=True, verbose_name="食物圖片（第一關用）")
    
    # 第一關：True=購物車(可吃), False=垃圾桶(避開)
    # 第二關：True=真(正確觀念), False=假(長輩謠言)
    is_correct_choice = models.BooleanField(verbose_name="正確答案（購物車/真 = True；垃圾桶/假 = False）")
    explanation = models.TextField(verbose_name="醫師溫暖衛教解析")
    reference_source = models.CharField(max_length=100, default="衛福部國民健康署《孕期營養手冊》", verbose_name="衛教資料出處")

    def __str__(self):
        return f"[關卡{self.stage}] {self.title}"


class PlayerSession(models.Model):
    nickname = models.CharField(max_length=50, default="新手媽咪", verbose_name="玩家暱稱")
    score = models.IntegerField(default=0, verbose_name="目前總分")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="遊玩時間")

    def __str__(self):
        return f"{self.nickname} - {self.score}分 ({self.created_at.strftime('%Y-%m-%d %H:%M')})"


class AnswerRecord(models.Model):
    session = models.ForeignKey(PlayerSession, on_delete=models.CASCADE, related_name='records', verbose_name="遊玩場次")
    question = models.ForeignKey(MythQuestion, on_delete=models.CASCADE, verbose_name="作答題目")
    user_answer = models.BooleanField(verbose_name="玩家選擇")
    is_right = models.BooleanField(verbose_name="是否答對")
    answered_at = models.DateTimeField(auto_now_add=True)

class Recipe(models.Model):
    TRIMESTER_CHOICES = [
        ('T1', '懷孕初期（未滿 13 週）'),
        ('T2', '懷孕中期（13～未滿 29 週）'),
        ('T3', '懷孕後期（29 週以上）'),
        ('ALL', '前中後皆可（全孕期適用）'),
    ]

    trimester = models.CharField(max_length=10, choices=TRIMESTER_CHOICES, verbose_name="適用孕期")
    title = models.CharField(max_length=100, verbose_name="料理名稱")
    description = models.TextField(verbose_name="營養說明")
    ingredients = models.TextField(verbose_name="食材與份量")
    steps = models.TextField(verbose_name="料理方法")
    cook_time = models.CharField(max_length=50, blank=True, verbose_name="預估時間")
    tips = models.TextField(blank=True, verbose_name="貼心小提醒")
    dish_image = models.ImageField(upload_to='recipes/', blank=True, null=True, verbose_name="料理圖片")

    def __str__(self):
        return f"[{self.get_trimester_display()}] {self.title}"

class FoodWish(models.Model):
    SOURCE_CHOICES = [
        ('search', '首頁飲食速查'),
        ('recipe', '請你跟我這樣吃（食譜）'),
    ]

    keyword = models.CharField(max_length=100, verbose_name="許願食材/關鍵字")
    source = models.CharField(max_length=20, choices=SOURCE_CHOICES, default='search', verbose_name="許願來源")
    wish_count = models.PositiveIntegerField(default=1, verbose_name="許願次數")
    is_resolved = models.BooleanField(default=False, verbose_name="已新增至資料庫")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="首次許願時間")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="最近許願時間")

    def __str__(self):
        return f"{self.keyword} ({self.get_source_display()}) - {self.wish_count}次"

class FoodGuide(models.Model):
    CATEGORY_CHOICES = [
        ('pick', '挑著吃（適量／注意挑選）'),
        ('avoid', '孕期先避開（不能吃）'),
        ('safe', '安心吃（推薦）'),
    ]

    name = models.CharField(max_length=100, verbose_name="食物名稱")
    category = models.CharField(max_length=10, choices=CATEGORY_CHOICES, verbose_name="分類")
    explanation = models.TextField(verbose_name="衛教說明")
    how_to_pick = models.TextField(blank=True, verbose_name="挑選方式／建議（挑著吃用）")
    reference_source = models.CharField(max_length=100, default="衛福部國民健康署《孕期營養手冊》", verbose_name="資料出處")

    def __str__(self):
        return f"[{self.get_category_display()}] {self.name}"