from g import *
M='/home/claude/t26/media/'
def bigdate(gid,top,big,sub=None,stampword=None,bigcol=INK):
    b=paper();l0=L();t(l0,(W/2,250),top,56,SEP,b=False);l1=L();t(l1,(W/2,500),big,170,bigcol)
    ls=[l0,l1]
    if sub: l2=L();t(l2,(W/2,710),sub,58,INK,b=False);ls.append(l2)
    if stampword: l3=L();put(l3,stamp(stampword),W-420,H-250);ls.append(l3)
    save(gid,b,ls)
# 1 dossier cover
b=paper();l0=L();d=ImageDraw.Draw(l0);d.rectangle([460,140,1460,940],fill=(214,190,140,255),outline=INK+(255,),width=4);d.rectangle([460,100,820,150],fill=(214,190,140,255),outline=INK+(255,),width=4)
t(l0,(960,300),'ملفّ تحقيق',70,SEP,b=False);t(l0,(960,470),'قنّاصا واشنطن',120,INK);t(l0,(960,640),'WASHINGTON D.C. — OCT. 2002',54,INK,ty=True)
l1=L();put(l1,stamp('سرّي',120,-14),1300,830);save('cover',b,[l0,l1])
# 2 question
b=paper();l0=L();t(l0,(W/2,300),'السؤال',60,SEP,b=False);l1=L();t(l1,(W/2,500),'كيف أفلتَ القاتل…',100);l2=L();t(l2,(W/2,690),'وهو أمامَ أعينِ الشرطة؟',100,RED);save('q',b,[l0,l1,l2])
# 3 map
b=paper();l0=L();photo(l0,M+'Beltway_sniper_map.png',W/2-250,H/2+10,760,900,rot=-2)
l1=L();t(l1,(1450,380),'23 يومًا',110,RED);l2=L();t(l2,(1450,560),'ماريلاند · فرجينيا · واشنطن',50,INK,b=False);l3=L();t(l3,(1450,700),'BELTWAY',70,INK,ty=True);save('map',b,[l0,l1,l2,l3])
bigdate('d2oct','2 أكتوبر 2002','آسْبِن هِيل','ماريلاند · مساءً')
b=paper();l0=L();t(l0,(W/2,220),'3 أكتوبر 2002',56,SEP,b=False);l1=L();t(l1,(W/2,470),'6',300,RED);l2=L();t(l2,(W/2,720),'قتلى في أقلَّ من 30 ساعة',80);save('six',b,[l0,l1,l2])
b=paper();ls=[]
for k,(x,lab) in enumerate([(1500,'لا سرقة'),(960,'لا معرفة سابقة'),(420,'لا رابط')]):
    l=L();card(l,[x-250,380,x+250,640],lab);ls.append(l)
l=L();t(l,(W/2,220),'رصاصةٌ واحدة · من بعيد',70,RED);ls.insert(0,l);save('nomotive',b,ls)
# moose card
b=paper();l0=L();photo(l0,M+'Charles_Moose.jpg',600,H/2,560,700,rot=-2);l1=L();card(l1,[1000,330,1720,560],'تشارلز موس','قائد شرطة مقاطعة مونتغمري');l2=L();t(l2,(1360,740),'+400 عميل فيدرالي',70,RED);save('moose',b,[l0,l1,l2])
# white van wanted
b=paper();l0=L();card(l0,[560,250,1360,520],'شاحنة بيضاء','المطلوب الأوّل',fill=(250,248,240,255));l1=L();put(l1,stamp('مطلوب',120,-10),1200,700);save('van',b,[l0,l1])
# profile
b=paper();l0=L();card(l0,[520,200,1400,470],'صورة القاتل','بحسب خبراء تحليل السلوك');l1=L();t(l1,(W/2,620),'رجلٌ أبيض؟ يعمل وحده؟',80);l2=L();put(l2,stamp('خطأ',150,-12),1420,820);save('profile',b,[l0,l1,l2])
# stops
b=paper();l0=L();photo(l0,M+'1987_Chevrolet_Caprice_Classic_in_Dark_Blue_Metallic_front_right_10-10-2026.jpg',620,H/2,900,620,rot=-2)
l1=L();card(l1,[1150,230,1760,450],'3 أكتوبر','توقيف · علامتا توقّف');l2=L();card(l2,[1150,520,1760,740],'8 أكتوبر','توقيف · بالتيمور');l3=L();put(l3,stamp('لا شيء مطلوب',80,-8),1450,900);save('stops',b,[l0,l1,l2,l3])
# van vs car
b=paper();l0=L();card(l0,[1040,300,1700,620],'شاحنة بيضاء','الجميع يبحث عنها');l1=L();card(l1,[220,300,880,620],'سيارة زرقاء','لا أحد يراها',tc=BLUE);l2=L();circle(l2,(170,250,930,670));save('vanvscar',b,[l0,l1,l2])
bigdate('d7oct','7 أكتوبر','بُووِي','تلميذٌ في الـ13 · نجا')
# tarot
b=paper();l0=L();photo(l0,M+'Tarot_Card_-_Death.jpg',700,H/2,520,860,rot=3);l1=L();card(l1,[1100,320,1740,520],'بطاقة «الموت»','وُجدت قربَ المكان');l2=L();t(l2,(1420,680),'«لا تنشروا هذا للصحافة»',58,RED);save('tarot',b,[l0,l1,l2])
# calls
b=paper();ls=[]
for k,(y,lab) in enumerate([(300,'خطّ البلاغات'),(520,'الشرطة'),(740,'كاهن · آشلاند')]):
    l=L();card(l,[640,y-90,1280,y+90],lab);ls.append(l)
l=L();t(l,(W/2,140),'مكالمات',70,RED);ls.insert(0,l);save('calls',b,ls)
b=paper();l0=L();t(l0,(W/2,330),'تشارلز موس، على الهواء',56,SEP,b=False);l1=L();t(l1,(W/2,540),'«لقد أمسكنا القنّاص…',96);l2=L();t(l2,(W/2,700),'كبطّةٍ في أنشوطة»',96,RED);save('duck',b,[l0,l1,l2])
bigdate('d17oct','17 أكتوبر · مكالمة','مونتغمري؟','ليست مقاطعة ماريلاند… بل ألاباما',stampword='جملة زائدة')
# chain of clues progressive
nodes=[('مكالمة',1640,300),('ألاباما',1240,300),('بصمة',840,300),('مالفو',440,300),('محمّد',440,700),('السيارة',840,700),('اللوحة',1240,700)]
def chain(gid,n):
    b=paper();base=L();ls=[base]
    for k in range(n):
        lab,x,y=nodes[k];l=L()
        if k>0:
            px,py=nodes[k-1][1:]
            if py==y: string(l,(min(px,x)+170,y),(max(px,x)-170,y),7)
            else: string(l,(x,py+90),(x,y-90),7)
        card(l,[x-170,y-90,x+170,y+90],lab,fill=(250,244,230,255),tc=RED if k==n-1 else INK);ls.append(l)
    t(base,(W/2,110),'سلسلة الأدلّة',60,SEP,b=False);save(gid,b,ls)
for n in range(2,8): chain(f'chain{n}',n)
b=paper();l0=L();photo(l0,M+'fp_crop.jpg',W/2,H/2-40,1500,780,rot=-1);l1=L();t(l1,(W/2,H-110),'بصمةٌ على مجلّة… تُطابق في 22 أكتوبر',64,RED);save('print',b,[l0,l1])
# muhammad
b=paper();l0=L();photo(l0,M+'John_Allen_Muhammad.png',600,H/2,560,760,rot=-2);l1=L();card(l1,[1000,330,1720,560],'جون آلن محمّد','41 عامًا · جندي سابق');l2=L();put(l2,stamp('مشتبه به',100,-8),1360,760);save('muhammad',b,[l0,l1,l2])
# plate
b=paper();l0=L();photo(l0,M+'1987_Chevrolet_Caprice_Classic_in_Dark_Blue_Metallic_front_right_10-10-2026.jpg',600,H/2,860,600,rot=2)
l1=L();d=ImageDraw.Draw(l1);d.rounded_rectangle([1080,330,1760,560],20,fill=(245,226,120,255),outline=INK+(255,),width=8);t(l1,(1420,445),'NDA-21Z',120,INK,ty=True)
l2=L();t(l2,(1420,660),'شيفروليه كابريس 1990 · نيوجيرسي',48,INK,b=False);l3=L();circle(l3,(1040,300,1800,590));save('plate',b,[l0,l1,l2,l3])
b=paper();l0=L();card(l0,[300,330,900,700],'ننشر الوصف','قد يهربان');l1=L();card(l1,[1020,330,1620,700],'نسكت','قد تسقط ضحيّة جديدة');l2=L();t(l2,(W/2,180),'قرارٌ صعب',80,RED);save('dilemma',b,[l2,l0,l1])
bigdate('d24oct','24 أكتوبر 2002','3:19','فجرًا · موقف استراحة قرب مايرزفيل',stampword='نهاية المطاردة')
b=paper();l0=L();photo(l0,M+'D.C._Sniper_1990_Chevrolet_Caprice_Trunk.png',W/2-180,H/2,1250,820,rot=-1);l1=L();circle(l1,(610,510,830,700));l2=L();t(l2,(1650,300),'ثقبٌ',90,RED);l3=L();t(l3,(1650,420),'قربَ اللوحة',56);save('trunk',b,[l0,l1,l2,l3])
b=paper();l0=L();t(l0,(W/2,250),'المقذوفات',60,SEP,b=False);l1=L();t(l1,(W/2,500),'11 / 14',220,RED,ty=True);l2=L();t(l2,(W/2,730),'عمليّة إطلاق مرتبطة بالبندقية',70);save('ballistics',b,[l0,l1,l2])
b=paper();ls=[]
for k,(x,num,lab) in enumerate([(1480,'23','يومًا'),(960,'10','قتلى'),(440,'3','جرحى')]):
    l=L();t(l,(x,450),num,220,RED,ty=True);t(l,(x,650),lab,80);ls.append(l)
save('toll',b,ls)
b=paper();l0=L();card(l0,[1000,300,1720,620],'جون آلن محمّد','إعدام · 10 نوفمبر 2009');l1=L();card(l1,[200,300,920,620],'لي بويد مالفو','السجن مدى الحياة');l2=L();t(l2,(W/2,160),'الأحكام',70,RED);save('verdict',b,[l2,l0,l1])
b=paper();l0=L();t(l0,(W/2,200),'الثابت في الملفّ',60,SEP,b=False);ls=[l0]
for k,(y,s) in enumerate([(380,'قاتلان… لا قاتلٌ واحد'),(540,'سيارةٌ عاديّة… لا شاحنةٌ بيضاء'),(700,'بصمة · مكالمة · مواطنٌ قرأ لوحة')]):
    l=L();t(l,(W/2,y),s,76,INK if k<2 else RED);ls.append(l)
save('facts',b,ls)
b=paper();l0=L();t(l0,(W/2,330),'من دفتر المحقّق',58,SEP,b=False);l1=L();t(l1,(W/2,520),'أخطرُ دليلٍ…',110);l2=L();t(l2,(W/2,700),'هو الذي يصدّقه الجميع دونَ تحقّق',76,RED);save('lesson',b,[l0,l1,l2])
b=paper();l0=L();t(l0,(W/2,H/2-60),'Rawi Zone',150,RED,ty=True);l1=L();t(l1,(W/2,H/2+110),'اشتركوا · فعّلوا الجرس',70,INK);save('endc',b,[l0,l1])
print('ok')
