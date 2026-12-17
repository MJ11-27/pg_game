import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from game.models import MythQuestion

questions_data = [
    # 第一關：拖曳題
    {"stage": 1, "title": "鮮奶", "is_correct_choice": True, "explanation": "鮮奶是非常優質的乳品類，富含鈣質與維生素 D，是寶寶骨骼與牙齒發育的重要關鍵喔！建議孕媽咪每天攝取 1.5 杯（約 360 cc）的乳品。"},
    {"stage": 1, "title": "蘆薈", "is_correct_choice": False, "explanation": "建議孕期盡量避開蘆薈，是因為蘆薈皮與葉肉之間含有一種叫「蘆薈素」的成分。它會刺激腸胃造成嚴重腹瀉，甚至可能連帶引發子宮收縮。"},
    {"stage": 1, "title": "橘子", "is_correct_choice": True, "explanation": "飯後吃柑橘補充維生素C，能大幅幫助鐵質吸收！但小心糖分地雷，建議每次吃「半碗至 1 碗」的鮮果，取代濾掉纖維的果汁。"},
    {"stage": 1, "title": "生菜沙拉", "is_correct_choice": False, "explanation": "生菜沙拉雖然低卡健康，但容易殘留大腸桿菌等細菌，孕期感染風險高出 20 倍，嚴重可能導致早產！吃蔬菜務必「完全煮熟」喔！"},
    {"stage": 1, "title": "鮭魚", "is_correct_choice": True, "explanation": "鮭魚富含優質蛋白質及 DHA，有助於胎兒的大腦、神經系統及視網膜發育。孕媽咪可以適量食用煮熟的鮭魚。"},
    
    # 第二關：長輩題（注意：企劃書第 8、9 題的題目與解答在文件裡有對調，這裡已經幫妳校正對應好了！）
    {"stage": 2, "title": "醬油迷思", "content": "懷孕千萬不要沾醬油啦！吃這種深色的東西，小孩生出來皮膚會黑溜溜的，以後會被笑。要多喝豆漿牛奶才會白！", "is_correct_choice": False, "explanation": "媽咪別擔心！寶寶的膚色是『遺傳基因』決定的，跟吃什麼顏色的食物完全無關喔！但要注意醬油的『鈉含量』，沾醬記得適量。"},
    {"stage": 2, "title": "米酒料理", "content": "懷孕就是要吃麻油雞、燒酒雞補一下胎氣啊！你放心啦，米酒煮滾揮發掉就沒酒精了，很補的，多喝兩碗！", "is_correct_choice": False, "explanation": "醫學證實孕期『完全沒有』安全的酒精攝取量。含酒料理就算燉煮兩小時，湯裡還是會殘留約 5% ～ 10% 的酒精，會透過胎盤影響寶寶腦部發育。"},
    {"stage": 2, "title": "吃飯先不喝湯", "content": "妳最近不是很容易孕吐嗎？吃飯的時候先不要配湯，等過一會兒再喝，這樣反而比較不容易想吐喔！", "is_correct_choice": True, "explanation": "媽咪，如果最近常常吃完飯就覺得噁心，不妨試試將食物和湯水分開攝取。有些孕媽咪這樣吃會比較舒服，平時仍要小口喝水補充足夠水分喔！"},
    {"stage": 2, "title": "螃蟹迷思", "content": "懷孕千萬不能吃螃蟹！螃蟹橫著走又太寒涼，吃了會難產、小孩以後還會愛咬人！", "is_correct_choice": False, "explanation": "這完全是沒有科學根據的說法！蝦蟹富含優質蛋白質與鋅，只要確保新鮮且完全煮熟，並確認媽咪對海鮮不過敏，適量享用是非常營養的喔！"},
    {"stage": 2, "title": "人參與當歸進補", "content": "懷孕初期千萬不要亂喝人參雞湯或當歸鴨進補，吃太補反而會害寶寶留不住喔！", "is_correct_choice": True, "explanation": "中醫觀點中，人參、當歸、紅花等藥材具有『活血化瘀』的作用，孕期隨意服用可能刺激子宮收縮。想進補請務必先諮詢中醫師！"},
]

for q in questions_data:
    MythQuestion.objects.get_or_create(title=q["title"], defaults=q)

print("題庫匯入完成！")