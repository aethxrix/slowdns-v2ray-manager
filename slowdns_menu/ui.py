# Protected module (slowdns_menu.ui) — Script by Terousd
import base64 as _b, hashlib as _h, hmac as _m, sys as _s, zlib as _z

_S = _b.b85decode("cYm87k?a1zpD|ii7>r<j")
_A = _b.b85decode("*?)TjDRvy{e)tbPq|fBT")
_B = _b.b85decode("hC$$G`Mla(UtepntQGqq")
_M = _b.b85decode("&LX@{mA1k(I+BA-Jd*5c-}ib(!vkI+p5x9UjF*yc")
_P = _b.b85decode(
    "&TbGDAdu6T?qg&00|lHhf$Q=p#KJ^VIW&H|fR45h*rx>ldW3KJH|=Fr6lXWDWqkhK<WUSS4cuZj-xneVScRboiIzx>OnXIitEl)R"
    "BIGA(kr}WcYB#sruNxtI7YW3GSB>s^$kCbkIY#Ufd^R^eQNp}Vpl$F6ELcqOau(bOS3bJW|JWu`_av&l(%&x**B)3oA*X1M)&i*V"
    "fcyLTi^QD{%LHj}?&Zi3T4NeOdl4WWmjMDr8h@JinYDtA3Fbaa0GNZj%s>QkkHe>&M6)^e<Ljn|?FVxx)Hm`D21?s^2TMsDUs8A}"
    "{8E21GVz9AkTa8bKRtd|MnfjX0Zqa0q(urC%8Q!AgN+3L<K(*kpkr1yo9Y&7E1j7nOlY-RdsTyU*r)S8%L9gMPz+Ma{|87KqLK}="
    "ImFn-`O=C$XWFr;!@@}1!)-8cbdgw79FRwqG4!aK+Ld>j-LF<9!VV9t0-`c?NjGF#q(bRMmBmUfc(NUrQ29t9F>8#%ABgT>yyIsm"
    "8C7vO^<#RB<x4Dn`9+Nqan@?gS=C|&eine4#F!n#`<`-Kq(rfMVvtf534sBzto_>;6uYB=f+P<#evL<waj(+uO5^Q#sqvg-W<g80"
    "q42}7)_^Qy;0bAI!rT}-*mWX6mX`|<CZ+8dlQFpe@T#XY3s(_fqr{0MIGAe%yK}E7i~9u}uPRknXnOInbvDkWK>tSEo>%#B@1W}n"
    "0%R14?rV+$xhGFXyEJ9DOa1GaLwEkgJ0g*P>IGGUA^^Ki;_e?$4)eT>PVxg%P1W{~sXvtqL+xsi_~eP%JGga<_aCHj@BPek1PK3a"
    "iE9hD0kF5OwNN2AMp$_xvlFi(Q9EVd4W52SNiuW68N%5HrH3)7Ffz#-46B9Ir^uNvUk(0BZ8b!HcQst-k}jE0c8FFV)bVy&BA%7D"
    "xoAu-#r){gWfGNxc-#2E?-k|et808v(?-5G>V;<7*@8DL&S@&ZO1O2c!1pqOj_c~uVfeV@GhSbi41#%s-1M5GAiTIjLiZ}zP-eN|"
    "=7Ai%kLXtz0ZR1%WE<{%D6Um~F<vo&@9gbh<}I@G>diLljNhG$A`<w>NiN!J;i-)i^OR4tD<XKcx98d7QW-#)^bhlg)^qXl3f5e!"
    "?z1dS=%L`n_9YLecn!`6mMh*>7#gTj-S(FS`!1VEWrm&GTtDBMJ$mA<3?itgb9biZ8u|6RS0D}J!7#8QO~H8}d#tT6s5HgLT&Z@G"
    "ZyQuJ$;W_;HoF(sZCYgfdb-~Y8L;+eaR=g4C`zI}=dyk%1s6YL#84_UH&(yRl44n*(%Ucm5VyS*yq?VeD<6`??~C$z!d#gq+u+LT"
    "(7%=o4aK*zvLPKlIU7Vq6|I){8#||B@fz1hYYin`64mWP4*1k?Z6S_l$TKsh`QG^(eObfuNZ+Suf9<6?`ozYl5x4Xt0UxyRTvukC"
    "mBM>$H20+qOL-qizM(ve*Hxzl*$x_Jkm&hoU~`{c4HCw8bwwLhC}g&B@`jeR`a~7(9}S7fx~xr)3&6D;kHZ;^PTCDo^WVsG0I$+l"
    "G-KH3&n4K+7UAn^j22{5O%O=$;GSi-&_Ju3>w^c?h4|6=`;ofQTV}fjos5K(oav%lTGy_!`L6bZvB&12M@cT>bS0@=`L~6XbA88?"
    "3K6P@-N5~cNeS2B8ie@8`+2_OuiVO9{2S^6y{uT^wL9__;|CK2PGpIlbHZ}q+dkdFI%VrwU4<ZNpvt9!Tx&8{{Q>C-;ohA30%lA("
    "aRDxbE;~V~pd=JRDZMmG%MWLcF`&$a%{kuNzGu#X(&Jh=w^(P-6J+;)rTg12Fhw2vnrb>G+J6|?OypJw9rOa-)TzPixyDF+K&oVf"
    "z__<bIWmqUVqyTXFvSIR|CPEb?!|u6))>!;$S8XmF`JX<dSU63Y;A-V<B*Z@)JD&d8&#2@V{Xd&a4E>!{2p{N=pX;+C)0nvE29%y"
    "%&><^JneF-a|A{04`|;$&scy|Vg#$!cKRG6gH5)0LkKj8F%}2jYF(vOY{gH8l^ZQ`qaNx6s!MMGBF&|msFkTcJ!rmGaoNgcWNtDn"
    "E7!aMI@WHY*ogLR$^TG~lC5pK+_TBqXy2>#rI4l78R>ZK+lTsM(7Tq>8l`I;sSc;KVKv0N#8r2P@YGF6h1>w`1-srdmhLb>r@G@a"
    "RqRjNKt1Jgz5S5*bu>;}tnOim05phzYRQOMmey3Y!+YcVhms;u+iMbGjdzxV?O`VXXpTBfP*3a*hUl9AG`d$aU&e_KNz$eqSXDEP"
    "<7WIIgd1kZ=)t`wSCgWg7Nl&!pLpc78)odmo>`3H`4$KP(m_86I%7tPHfvDyu12L_^fAoky&=gMGdG~O$Agh(bVu8X>2-Csc&V#e"
    "xt}8I;KSBrYzyi^R`^<yRh$gYrvd?+1k)D@U&6AG_){V)#m~TYf?%09#*>`OigZp-M#c&rOH0^B=6a*#TsyC-Y}l-SYNj0OGSW&f"
    "SHDP@Te8(b-rEpLCMZAcM-au-fRVHAaeV>Mgv@UU7VNcU9f4pe>>NPfL=t=U_DVM)Veq;VM^E{d-pD+;mh~Tn>_e-w%zTO(dw$r^"
    "2@4Y-mwc@qPYrX|Y-@i+!P~s6fX-m@Ghxmd;hj7jYTk~lax^CgqG}ilGi1;qHzgL25yCs;Bq#L&g}sXpMt*Qr;!_P(MZ#)Ow;rsf"
    "cV4u;pfJ}|rg$4ml|XQ7<Z&=k##mgh%#E9r`B6>u@E`vpJs6g^Cq^+6k!gM!_gnVmpKL73{AZ5nxn$<(DW+c#Gm?eB8Q9G2?v=a_"
    "GP8Zv#XH+i?GsaX)8-M{W?DJ~a!oUS*4~SqT-%1%yKT8#^+zs{`b!5l;{#b)bfyy40;M^lbs8g7D!HP5(9KchN&3_%t{6+->Oo~0"
    "c@?^yj-A{GngUSLnk=<T(Yz{?DzGa`AJh_&y#Fh~=1KXK&es-{xBMtN-O0IXKsSOG9Lpkyj4)4UgS1)okbh702#&sTF?A1fk&wwf"
    "xDor2!A}oDOnV?gCf;zI`Txnf1s}8o0zq-+j^ze1zMGCPr!N9`VbRX0qhanafzLnOd!(V&0|iyc9(RTG->#vo;rVGTR7%_83#JnN"
    "!kBR)X^26g&dJ@%y$~fpPp|wh6Cj&tyOynmI=}3+x`3W`ZQohtUzI|LKwf>;cczqrN;%u0%VzXst+!I_`jY_W*g(u)iA%(!0V9&m"
    "^b>`=$7SI2Y|@#-p|`0794ydQj|VL>j)Ht_j}_6RRLZr7Vj|S51}vzJXdkFiV}wO<@gDvH*P<lheEV2pf;18%*cTV0k;sfH%5+^%"
    "GO%Bts=`No$ptRhG~kEIs{lVvgXI7$z1+FYkG~^E^DoR2Xc+Y?+ey<#SbTHtWUz6+>`ScT1slM{;H6V=PbK6+BGC}wvkzeQ4T3V*"
    "TW0-dWEQTNdb>{|g?NI5(xjFGXB^g0=%V|2<hn(&5V3<LQ};w*8i3l^ln3OQWac09<XYwt7X$A{B&>C^S{(5T^f3^Tq^w?xgWm_("
    "f!`W&ZmZ*ryQp*~6>CZ3H+k7H{C<}kmaK@I<p2@4W(9hV-F?;88rtGK0u2KQ<DA^W*qq2hBxn&;?4Z0r9cshdCJA@yeF%ILz{0hg"
    "Te$%nbZe0)t?_&ujlx&k;E9cimd&mL8%+j6+r%!{X8uenFSgXDXP}YCq9INHl<3gyoatOCFwvZZFcI3HXfFQW?Rq&lbakF=vl!^I"
    "L2pKCni3wKKbku~*qX0@SrXyp=u6wy!D#yT#7{dDY3+uOEKxT({*c$S`)mk&N#n7z^O86#Q$7>NW}s3-Uwo1%5`Qb+>UkG21YXI#"
    "52y7_tv?lW?tS><H!hcZlJ?G&MDhhPk)s_>dq7O!8!(-DiVPy?$x^zLk8pzGbADlTZUZ158QWP8No<}y1;p{PR?y+vKQQV~%@10;"
    "$i9zDKMHw-r=;bz25P(4xzpr)j=$7c*QY6G<Dg;F=7~*}gx<H0igO>u%)JB->ak+8^o?Jv1;|z5_)7+IDB2_2%Qxonf7$O%@AAx~"
    "k@3$NBH@1~&YIVRd=2Rp&*E7tEuY?8MS<-j57Yec{1ZDOiz5GFpSWLi-#MQ!j|-Vta37v@Q!vOnu2s;>g4)RkOIzkT>F}g#Ez4Mt"
    "EX4V7C<0piyI}(g9g1$H87<l&j4xV`jPo(&zT~XvKFiQxjqXi4@sBB5s_VNP$c)^%@So(jhrWozZi4EEh5meAR#}*P0$dqvGPL_c"
    "kDED=?2Rbd5_5?@ndjljl?&R2nTCjP@6$pW_)0`4_jcudGA@^u%d;i|XKT;GxxV;>+pw1TWhRG9oUD)3f54HYJfrO=p8Q6?zs2Ar"
    "Z))tsFhTnUDn7s2EWl@!LV4-bDH<u@wp;^TykIrjIET=DQ6)CgX*m^ohVmdVF&N8R^&K1liK)#MUg?oapNrA$+-nR~!TU3}QyWm}"
    "Xvb7))5RJDWadqrIZ@PVaH$J7SB2Z2ayUo4Zd7GTu~kK6|5Oslskqac5FI6(^L8<9ynO=bN*XTSob3%jqM4W&DG<$I9TIAWUU&F2"
    "vnkWBr<eoo2wgf=P=t*k$qNr2Mp4={Yt|0Ug?ss|>U8olIdm1@S2p%)c$Hdnk>iQJpD<1S=2lea7W`^n^&F(_5c{VW4C{MK+Ep#("
    "O%*k2t1M=4O@;eGtydX<-h>kWqB{jywpO$$Eyzg~Cq%Yr6T|ji?c5C#3M1UsTQ{sR0B0^75$3$FU}=u)OEK80*@ctNW?&~68~mlG"
    "VavkLTw}p`-4`>z$gjE{d}M$p^(jeNwq4Wq^i^bW`%ll1aurQeI5MDPaho5`wO!0Cn+$sMZ77(4Rj<1RgJW%qr9V*qvt`|X60-JT"
    "jl)unUVBDMe`|sR^8IyrsxTK(BTmV*@Fn;$&24?lbzq@~=b`$E5fxrA6^4!yA8&eijstgh=^%dX<8OrN(oV`KT;PPJkL!r{?Je*U"
    "`f$|lgj?Kxlu5ek!>?wzQ<DN`M)E<aE|nR4xEKI~LiXZtGD*ZRPkfm^bgkUH_7zzC&RaxAcuQa+9PhtIV_j?tVqE7gMd`2U;#a}O"
    ")R5AY5Nd*+ZNPH456YP`{F{QdPSQLt=kh{eGf;#Ri=TA;JYoxfRv<P;Dm6QFPmH;Omq{Fss5`y4O^V1ZJD_xjc!jQY{gzGI0%zAt"
    "B4UmYiD;@6N#1iPsJ12h_C+|bx-Hm?u~%aM(5zsSe4p>QNVxa2cP%UP^_90-MB>@7C`JwT%K4zIP!W6PNsQo>Z3pXVo*6nH>NqSM"
    "h!BzEb-%2x=+O3HWYf_S)Z?J^vj%z6F~$7uU_Ta8<@;ho;Fg8(&%}3(Kl_E0d)RE851e>gi(zDLT&(firTy42q99i~v3`NRo-yba"
    "{;4fRx=?s9hgg<Kohc-WN^Exx7lV(i2lM@O<JWDv7r>12V}o!Qng7|P+7Vh%IHAPV7&}5}uNkF>%#0UH&HtwMDg({-vS)~jYwI#`"
    "wwy`IvyF}FzoQB)4f#bW5~W*_Tg-k{=-}<#0wp3x66v?0gc_K`Dl+uHYh!>o@bSOl&Ug37b}XKCH?rKNm6*BLZFyt~y6c0J(2`>A"
    "EdkZ6)k-a-PbqJehzRSBw)M`^?q}+fooMp|^~t0;+CbrLZ#P21KQc>ou^0YAEMO%MqL@w3&%D*MEdVy;lhRK^#8^O5Pe}$=3>Cd1"
    "nqPFM2I)`S8uw%?D?TEf{e9sDR7n)%l&$}(r)g4r5(~6UI7-&~aACFh2RAuqP-97V*GDiLet($Bi|nznO<S8}Arkx!2ewj%0oD+k"
    ";`gIYiqJAGO1RYuWFX}^w~pdQsSZzfrqCs!lq8%9VbCOHSh%f_Yu!?MbP|JcLt7u>WjTrClwUTe<BuzJou^tC)LsO^4VF{Bx@VSj"
    "l!0x%JXfEvNJu;ws$w%d(k%4<qUP-PF!<tQ%NEw4Yw=N2*r928Jtk(2{t%3gQPh<(+~g69kF~_Grwj-Lco~#wE&A#o$!AFD6^M7o"
    "^&+B5N5l#jPqwRVf@*7-K2Ua<aZ#2lOj-N|jxO5`?c{lT1A%$^XMw~YozObl)@KdsxgVU`BzwgmAhH;?&9}LJ4|1(f>Y_I*+4fK_"
    "GrSA}3@;TIkA01)ApQC^-6j3K@V=!%`fhR`57$1=GmXf@g<s$sW~TT`FD`U0r6!YW=+@-!*xg*ifWJ73O>e(4D16wly*72J;9JhV"
    "^PVM->KmcnRuk;CWmA7>3oOBho6r&}d_-TF{icHaw%7c%?!XU$r`&Ax34@@=@eqr$zOaTfk6Wd@DYB0O!{ZzD;@$`2&5IO?V73}d"
    "2{VUOkS%=9KA_oH@ZC_?yEE*O)+Ja`5UGJqPTu%6RaZ_h0$g2zXfQ?^9eMKjsuzm3pt6-y>bdXD=-Ln+oSZ%x`+8$ngz<kxZ5eoo"
    "=fIxT2}{9i_3Snt>w-GW4qOas%Z`x+SDK=wZcP`w6xbwLy9R0XHL2q~p~R6yho|>Ak07kM;vc*J%lrIs<?g<2|MPooKDy(aX~j5K"
    "c-rlxD#l?5<L=Td(jZaNAKa&rs{"
)

def _boot():
    _k = _h.pbkdf2_hmac("sha256", _A + b"Script by Terousd" + _B, _S, 20000, dklen=32)
    if not _m.compare_digest(_m.new(_k, _S + _P, _h.sha256).digest(), _M):
        _s.stderr.write("Integrity check failed: unauthorized modification.\n")
        _s.exit(1)
    _ks = bytearray()
    _i = 0
    while len(_ks) < len(_P):
        _ks.extend(_h.sha256(_k + _i.to_bytes(4, "big")).digest())
        _i += 1
    _src = _z.decompress(bytes(_x ^ _y for _x, _y in zip(_P, _ks[:len(_P)]))).decode("utf-8")
    if "Terousd" not in _src or "@about_terousd" not in _src:
        _s.stderr.write("Integrity check failed: missing attribution.\n")
        _s.exit(1)
    exec(compile(_src, "<slowdns_menu.ui>", "exec"), globals())

_boot()
del _boot, _S, _A, _B, _M, _P
