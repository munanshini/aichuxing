/* 整个文件都要的：城市、清单、时间、短途的规则 */
export const WHOLE = /^(00-data|00b-cities|02-trip|02b-near|02c-any|03-data)\.js$/
/* 页面上用得到的。点名以后，它们用到的会自动带上 */
export const ROOTS = `
C CF U TRIPS TR S SS KT BASE TODO STG SPOT ZN OFF BAGS BN VERN
save load use within CT stgNow syncK newId endT isD on item raw all gone cnt queue now todoLeft hit fresh bad mustOf moved ux unNo off0 ids doTx prog wing WL pos PB SZ DIM MB cOf
T remAt lab NX lvOf durH away dayN dayOut goneB locD onWay hd txt MW duo diff clk dayW
names REM nxK nxT jet
nextUp when lefT farN ordL wearOf ownT first1 NT
HBD HBG hb setHb hbA hbC hbFx okTp durZ
lg lgS LGI pastT arcAll dyN kOf
MYL MYK MYX DOX DOW DOS myN myNew myOn myOf myAdd myDel myClr myCh myG myK0 nmNew nmOf nmTo myS inT doOf doAdd fixHb
srchC addU regU ZNS isLite waysOf wayN wayDef wayOf WAY wy leaveAt backAt callAt legAt stgOf isDay kit todoOf spotOf hmN hmK hcK hcN regH toH HOME dstH zoneOf clim span wx qOf pin rng deg WN PLUG PGT
rems remT calTx REM
getWx AL alW wxSync wxSrc wxAt
shareL link tag rdTag putTag calIn zip2 unz cdWords cdKind mvL mvPre mvDo
snd dark hsh pkC HOTC HOTW
ttSub bagLeft why alW memo lgOut setMust kinds guess TIP
yrD rgD unL unO chN calN
`.trim().split(/\s+/)
/* 画网页的，不带过来；head.js 里有小程序自己的写法，或者页面自己画 */
export const STUB = new Set(`
$ $$ P APP OV SW LAB WEB PT PROTO SIM LIVE INWX IOS HSA RED still oflSync stuck oflT esc toast szNow nowH NOW0 OFM off ac AC buzz TAP wxGet wxShow needM localStorage location
pop popAll show home rHome rAll rMon rBelt rBar voStop vsStop inert undoX
`.trim().split(/\s+/))
/* 第一版用不上的大块资料，留个空的：47 处可逛的地方（到当地看看是第二版） */
export const EMPTY = new Set(['PL'])
