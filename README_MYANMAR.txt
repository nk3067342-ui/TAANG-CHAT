TAANG CHAT ONLINE - စတင်အသုံးပြုရန်

ဒီ ZIP ထဲမှာ ပါဝင်တာ
- Register / Login
- တစ်ဦးချင်း စာပို့ခြင်း
- ဓာတ်ပုံ၊ ဗီဒီယို၊ PDF၊ Word၊ Excel နှင့် ခွင့်ပြုထားသော ဖိုင်များ ပို့ခြင်း
- ဖုန်းနှင့် ကွန်ပျူတာ မျက်နှာပြင်အလိုက် ပြင်ဆင်ထားသော UI
- Render deployment အတွက် Procfile နှင့် render.yaml

အရေးကြီးသောအချက်
ဒီ ZIP ကိုယ်တိုင်က အင်တာနက်ပေါ် တင်ပြီးသား မဟုတ်ပါ။ အများသုံးနိုင်ရန် Hosting service တစ်ခုမှာ Deploy လုပ်ရပါမယ်။
render.yaml မှာ persistent disk ပါဝင်ပါတယ်။ Hosting provider ရဲ့ လက်ရှိ plan/စျေးနှုန်းအလိုက် persistent disk သို့မဟုတ် အမြဲတမ်းသိမ်းဆည်းနိုင်သော storage ကို သတ်မှတ်ရပါမယ်။
အခမဲ့ hosting အချို့မှာ app အိပ်သွားနိုင်ပြီး local file/database များ ပျောက်နိုင်သည်။ Production အတွက် PostgreSQL နှင့် သီးသန့် object storage သို့ ပြောင်းသုံးရန် အကြံပြုသည်။

Deploy မလုပ်မီ
1. GitHub account ဖွင့်ပါ။
2. ဒီ project folder ကို GitHub repository အသစ်ထဲ upload လုပ်ပါ။
3. Render account မှာ GitHub repository ကို ချိတ်ပြီး New Web Service ဖြင့် deploy လုပ်ပါ။
4. render.yaml ကို အသုံးပြုပါက persistent disk ကို support လုပ်သော plan ကို စစ်ဆေးပါ။
5. Deploy အောင်မြင်ပြီးမှ ရရှိလာသော https://...onrender.com လိပ်စာကို ဖုန်း/ကွန်ပျူတာတွင် ဖွင့်နိုင်ပါမည်။

Local စမ်းသပ်ရန် (Windows)
1. Python ထည့်သွင်းထားပါစေ။
2. Terminal ကို ဒီ folder ထဲမှာ ဖွင့်ပါ။
3. python -m pip install -r requirements.txt
4. python app.py
5. http://127.0.0.1:5000 ကို ဖွင့်ပါ။

အကောင့်ဖွင့်ရန် Username အနည်းဆုံး ၃ လုံး၊ Password အနည်းဆုံး ၈ လုံး ထည့်ပါ။
တစ်ယောက်ချင်း စကားပြောရန် အခြားအသုံးပြုသူတစ်ဦး Register လုပ်ထားရပါမည်။

လုံခြုံရေးနှင့် ကန့်သတ်ချက်
ဤသည် စတင်အသုံးပြုနိုင်သော MVP ဖြစ်ပြီး WeChat အဆင့် ထုတ်လုပ်ရေးအဆင်သင့်၊ အပြည့်အဝ လုံခြုံပြီးသော စနစ်မဟုတ်သေးပါ။ Group chat, read receipts, voice/video calls, push notifications, admin dashboard, email verification မပါသေးပါ။ Public launch မလုပ်မီ CSRF protection, rate limiting, malware scanning, PostgreSQL, object storage, backup နှင့် privacy policy များ ထပ်မံတည်ဆောက်ရပါမည်။
