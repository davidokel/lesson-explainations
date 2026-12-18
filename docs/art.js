const navy='#202844',white='#fffdf6',gold='#ffcf47',mint='#58dfb6',red='#ff674f';
const path=(d,c="none",w=4)=>`<path d="${d}" fill="${c}" stroke-width="${w}"/>`;
const oval=(x,y,r,c,h=r,w=3)=>`<ellipse cx="${x}" cy="${y}" rx="${r}" ry="${h}" fill="${c}" stroke-width="${w}"/>`;
const group=(t,g)=>`<g transform="${t}">${g}</g>`;
const glint=(x,y,k=1,c=white)=>group('translate('+x+' '+y+') scale('+k+')',path('M0 -13Q2 0 12 0Q2 1 0 13Q-2 1 -12 0Q-2 -1 0 -13',c,0));
const art=(bg,shapes)=>`<svg viewBox="0 0 400 200" aria-hidden="true" stroke="${navy}" stroke-linecap="round" stroke-linejoin="round" style="background:${bg}" width="100%">${shapes}</svg>`;
const dots=(items)=>items.map(([x,y,r,c])=>oval(x,y,r,c)+oval(x-r*.28,y-r*.32,r*.24,white,r*.22,0)).join('');
const shine=glint(78,67)+glint(295,40,.72)+glint(321,125,1.1)+glint(111,143,.55);
const drop=(x,y,k)=>group('translate('+x+' '+y+') scale('+k+')',path('M0 -14C-24 16 24 16 0 -14','#70e3ff',2.5)+oval(-3,0,2,white,3,0));
const leaf=(x,y,k,rot)=>group('translate('+x+' '+y+') rotate('+rot+') scale('+k+')',path('M0 0 Q-8 -52 75 -39 Q58 18 0 0','#39b779')+path('M2 -1L52 -28M24 -13L28 -28M35 -18L46 -14','none',3));
const berry=(x,y,k)=>group('translate('+x+' '+y+') scale('+k+')',path('M-1 18C-30 1 -19 -19 -1 -15 C18 -19 28 0 -1 18','#fa4154',3)+path('M-12 -14L-4 -14L0 -23L5 -15L13 -13L2 -7Z','#47bf76',2)+oval(-7,-2,2,white,3,0)+oval(4,4,1.6,gold,2,0));
const pictures={
lesson:art('#ffe18b',shine+oval(201,177,80,'#e7ae4e',9,0)+group('rotate(-10 200 100)',
path('M156 35 Q156 50 148 56V156Q151 172 200 172Q249 172 252 156V56Q244 50 244 35Z','#fd614a')+
path('M150 126 Q200 144 250 116V154Q246 168 200 168Q154 168 150 154Z','#d94444',0)+
path('M148 69 Q190 88 252 60V97Q188 124 148 104Z','#ffaf3d',0)+
oval(200,36,47,'#d0dfee',11)+oval(201,34,38,white,7,2)+oval(202,32,11,'#98b2d3',4,2)+
oval(200,104,35,white,36)+path('M202 74L178 110H196L190 134L222 96H204L212 74Z',gold,3)+
path('M157 154Q196 169 243 154','none',3)+drop(236,124,.8)+drop(165,72,.65)+drop(228,65,.45))+
dots([[117,51,10,'#58d0eb'],[100,115,17,'#78d8ff'],[285,78,15,'#ff8fa2'],[288,140,8,mint],[136,21,5,red]])+
path('M111 87L91 79M289 109L307 97M259 42L270 24','none',3)),
dye:art('#cabaff',shine+oval(201,175,94,'#a58adf',10,0)+group('rotate(6 200 100)',
path('M179 34V75L131 146Q118 170 151 170H250Q280 170 268 146L221 75V34Z','#e9faff')+
path('M158 106Q181 94 205 105Q224 114 242 106L266 148Q275 168 251 168H148Q125 168 135 147Z','#60d5ef',0)+
path('M151 124Q174 105 202 125T250 119L265 149Q274 168 247 168H149Q129 168 136 147Z','#668bff',0)+
path('M181 40H220V49H181Z','#b6d5fe',0)+path('M178 26H223Q236 34 224 42H176Q164 34 178 26',white,3)+
path('M188 53V76L168 107',white,0)+path('M170 123L153 148','none',3)+
dots([[217,135,12,'#fe6aab'],[177,146,7,'#f199ff'],[198,113,7,'#ff65a5'],[238,152,5,'#fc78bf'],[189,93,4,red],[205,67,5,'#ef88df']]))+
dots([[140,73,14,'#ff7ab2'],[100,115,7,'#56d4ff'],[265,56,9,'#70f0bf'],[288,99,16,'#ff77b6'],[198,12,6,'#ff6fae']])+path('M118 87L107 95M280 68L290 76M123 41L114 26','none',3)),
sunlight:art('#abeaca',shine+oval(195,181,82,'#76cea0',8,0)+
group('translate(274 61)',Array.from({length:10},(_,i)=>group('rotate('+36*i+')',path('M0 -36V-44','none',3))).join('')+oval(0,0,29,gold,29,3)+oval(-9,-9,6,'#fff4aa',4,0))+
path('M189 168Q210 105 164 29','none',7)+leaf(192,95,-1.04,46)+leaf(176,51,.72,-12)+leaf(193,81,.86,12)+leaf(199,155,-.87,25)+
path('M200 103C133 80 138 181 209 178C275 174 277 79 200 103Z',red)+
path('M174 161Q240 182 251 112Q268 152 220 174Q198 181 174 161','#e54140',0)+
path('M200 104L182 92L200 96L212 78L215 96L237 91L219 106L227 118L205 112L181 121Z','#30ba70',3)+
oval(175,132,8,'#ffbaa3',11,0)+oval(186,146,4,white,4,0)+drop(116,119,1.15)+glint(96,43)),
volcanoes:art('#9bdbfa',glint(68,61)+glint(304,40,.7)+oval(281,94,36,'#ffe171',36,0)+
path('M0 150L61 90L161 161L307 103L400 158V200H0Z','#69b2c1',0)+
path('M0 171L85 138L169 179L337 131L400 145V200H0Z','#49849c',0)+
path('M188 73C152 74 166 47 140 50C103 50 111 15 141 22C158 -6 186 6 188 25C218 5 231 45 208 51L213 76Z','#fff2dc',3)+
path('M70 192L134 132L174 76L224 76L251 119L324 192Z','#775585')+
path('M79 189L158 117L126 178L189 106L179 159L210 188Z','#b5849a',0)+
path('M221 104L258 186L316 189Z','#493c69',0)+
path('M173 75L227 75L253 119Q263 146 240 136L220 112L228 158Q223 184 203 153L188 109L167 139Q135 152 149 117Z','#ff6139',3)+
path('M181 80H218L229 101L203 91L213 133L194 96L168 115Z','#ffda45',0)+
path('M190 65Q178 46 159 50M212 65Q224 37 255 48','none',5)+dots([[248,36,6,red],[148,64,6,gold],[198,42,6,red],[268,47,4,red]])+
path('M0 200V180Q88 152 145 200M400 200V175Q324 152 276 200','#389976',0)),
cake:art('#ffc5cb',shine+oval(201,172,121,'#ed929d',11,0)+oval(200,158,116,'#fbffff',22)+oval(200,156,94,'#c1e6ff',13,0)+
path('M124 70L272 79L271 148Q204 175 125 143Z','#e79b50')+
path('M126 100Q204 128 270 107V128Q205 150 126 120Z','#fff1d7',3)+
path('M126 111Q200 138 270 117','none',4)+
path('M122 73Q118 113 141 97Q151 89 155 111Q167 133 176 101Q186 91 201 109Q215 123 223 105Q238 92 247 109Q267 120 274 91V79Z','#fff8e7',3)+
path('M121 73Q143 17 239 46L274 79Q221 104 121 73Z','#fff5d9')+
path('M135 67Q154 47 180 51','none',3)+berry(183,42,.97)+berry(220,58,1.1)+berry(167,66,.84)+glint(266,33)+glint(98,105,.75))
};
pictures.fractions=pictures.cake;
pictures.diffusion=pictures.dye;
for(const key of ['heart','ridge','clues']){
 pictures[key]=`<svg aria-hidden="true" viewBox="0 0 400 200" preserveAspectRatio="xMidYMid slice"><image href="${key}.jpg" width="400" height="200" preserveAspectRatio="xMidYMid slice"/></svg>`;
}
