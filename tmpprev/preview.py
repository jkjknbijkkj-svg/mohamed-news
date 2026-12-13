import base64, sys
from pathlib import Path
from newsbot.render import Renderer, render_news
out = Path("out"); out.mkdir(exist_ok=True)
samples = [
    ("ai", "إنفيديا تكشف عن شريحة جديدة لتسريع نماذج الذكاء الاصطناعي",
     "أعلنت إنفيديا عن شريحة Blackwell Ultra الجديدة التي تقول إنها أسرع بمرتين من الجيل السابق في تشغيل نماذج الذكاء الاصطناعي الكبيرة، مع استهلاك أقل للطاقة. وتبدأ الشحنات للعملاء من الشركات الكبرى في الربع الأول من 2027.",
     "The Verge", "chip"),
    ("ecommerce", "أمازون تختبر توصيل الطرود بالطائرات المسيّرة في مدن جديدة بأوروبا خلال العام المقبل",
     "قالت أمازون إنها ستوسع تجربة توصيل الطرود بالطائرات المسيّرة إلى ثلاث مدن أوروبية جديدة العام المقبل، بعد نتائج جيدة في الولايات المتحدة. وتهدف الشركة إلى توصيل الطلبات الصغيرة في أقل من ساعة، لكنها ما زالت تنتظر موافقة الجهات المنظمة في كل بلد، وتقول إن الخدمة ستبدأ بعدد محدود من العملاء القريبين من مراكز التوزيع قبل توسيعها تدريجيًا إذا نجحت التجربة.",
     "Reuters", "parcel"),
]
with Renderer() as r:
    for i, (cat, h, s, src, vis) in enumerate(samples, 1):
        p = render_news(r, cat, h, s, src, out / f"sky-{i}.jpg", style="sky", visual=vis)
        b = base64.b64encode(p.read_bytes()).decode()
        print(f"IMG{i}BEGIN"); print(b); print(f"IMG{i}END")
