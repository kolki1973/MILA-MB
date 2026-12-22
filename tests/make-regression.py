from pathlib import Path
import re
d=Path(__file__).resolve().parent
s=(d.parent/"mb.lua").read_text()
names="""mila_rune_branch mila_poison_branch mila_poison_branch_pending mila_poison_prepared
mila_branch_reserves_ready mila_branch_readiness mila_branch_quarantined mila_risk_commit_active mila_branch_allowed
mila_rune_entry_allowed mila_choose_rune_goal_by_danger mila_progression_next
mila_stair_destination mila_record_transition mila_recent_reverse_escape
mila_known_downstairs_destination mila_known_downstairs_features mila_known_exit_intent
plan_mila_known_exit_now plan_mila_known_exit_retreat plan_mila_last_exit_descent mila_retreat_stair_allowed
mila_retreat_severity plan_mila_poison_protection plan_long_rest plan_rest_one_turn
mila_prune_future_memory startstop mila_resupply_poison_shortage mila_supply_priority
plan_mila_readiness_progress mila_autonomous_continue plan_mila_terminal_stuck mila_floor_deferred mila_vaults5_entry_ready""".split()
src=[]
for name in names:
 m=re.search(r'^function '+name+r'\([^\n]*\).*?^end\n',s,re.M|re.S)
 assert m,name
 src.append(m.group())
harness=r'''
local n=0
function ok(x,msg) n=n+1; if not x then error("FAIL "..n..": "..msg,2) end end
function eq(x,y,msg) ok(x==y,msg.." got="..tostring(x).." expected="..tostring(y)) end
local turn,hp,maxhp,poison,temporary,permanent,poisoned,survival=1000,139,139,0,false,0,false,139
local stock,found,runes={}, {Snake=true,Swamp=true,Lair=true},0
local build=true
local function supply(heal,cure,tele,blink,resist)
 stock={["potion:heal wounds"]=heal,["potion:curing"]=cure,["scroll:teleportation"]=tele,["scroll:blinking"]=blink,["potion:resistance"]=resist}
end
function count_item(c,n) return stock[c..":"..n] or 0 end
function find_item(c,n) return count_item(c,n)>0 and {class=c,name=n} or nil end
function mila_fire_build() return build end
function mila_fire_late_preparation() return false end
function player_property() return permanent end
function branch_found(b) return found[b] end
function branch_exists(b) return found[b] or b=="D" or b=="Orc" or b=="Elf" end
function have_branch_runes() return false end
function branch_depth(b) return ({D=15,Lair=5,Orc=2,Elf=3,Snake=4,Swamp=4,Vaults=5,Zot=5})[b] or 4 end
function make_level(b,d) return b..":"..d end
function make_level_range(b,d,last) return b..":"..d.."-"..last end
function parse_level_range(x) return x:match("^([^:]+)") end
function branch_end(b) return b..":"..branch_depth(b) end
function explored_level_range() return false end
function mila_route_range_done(b,f,l) return b=="D" or b=="Lair" or b=="Orc" end
function mila_preparation_detour() return nil end
function autoexplored_level() return true end
function lair_branch_order() return {"Snake","Swamp","Shoals"} end
function mila_level_range_allowed(x) return mila_branch_allowed(parse_level_range(x)) end
function mila_autonomy_note() end
local notes={}
function note(x) notes[#notes+1]=x end
function say(x) note(x) end
you={turns=function() return turn end, hp=function() return hp,maxhp end, res_poison=function() return poison end,
 extra_resistant=function() return temporary end, poisoned=function() return poisoned end,
 poison_survival=function() return survival end, num_runes=function() return runes end, where=function() return where end,
 caught=function() return false end, confused=function() return false end, constricted=function() return false end,
 teleporting=function() return false end, mesmerised=function() return false end, status=function() return false end}
function hp_is_low(pct) return hp/maxhp*100<=pct end
function hp_is_full() return hp==maxhp end
function teleport_pending() return false end
function in_portal() return false end
function mila_resupply_branch(b) return b=="D" or b=="Lair" or b=="Orc" or b=="Elf" or b=="Snake" or b=="Swamp" or b=="Vaults" or b=="Zot" end
function parent_branch(b) if b=="Elf" then return "Orc",2,2 elseif b=="Snake" or b=="Swamp" then return "Lair",2,2 elseif b=="Orc" then return "D",12,12 end end
function branch_entrance(b) return "enter_"..b:lower() end
function stone_stairs_type(f) if f:find("^stone_stairs_down") then return 1,f:match("_(i+)$") elseif f:find("^stone_stairs_up") then return -1,f:match("_(i+)$") end end
function branch_stairs_type(f) for _,b in ipairs({"Elf","Snake","Orc","Swamp"}) do if f=="enter_"..b:lower() then return b,1 elseif f=="exit_"..b:lower() then return b,-1 end end end
const={dir={down=1,up=-1},explore={reachable=3,explored=4},autoexplore={full=4}}
local current={feat=4,safe=true,threat=0}
local landing={feat=4,safe=true,threat=0}
function get_stairs() return current end
function get_destination_stairs() return landing end
local feat="stone_stairs_down_i"
view={feature_at=function() return feat end}
crawl={take_note=note,mpr=note}
function unable_to_use_stairs() return false end
local immobile=false
function unable_to_move() return immobile end
function dangerous_to_move() return false end
function mila_retreat_committed() return true end
function mila_fear_retreat_active() return false end
local moved,descended=false,false
function go_downstairs() descended=true;return true end
function positions_equal(a,b) return a.x==b.x and a.y==b.y end
function position_sum(a,b) return {x=a.x+b.x,y=a.y+b.y} end
function hash_position(p) return p.x*100+p.y end
local p={x=2,y=0}
local step={x=1,y=0}
local down_dist,up_dist=1,6
function get_feature_map_positions() return {p},{"stone_stairs_down_i"} end
function best_move_towards() return {move=step,dist=down_dist,dest=p} end
function mila_prefer_dry_retreat(r) return r.move,r.dist end
function mila_recent_threat_near() return false end
function get_monster_at() return nil end
function emergency_retreat_step_ok() return true end
local frontier=false
function map_has_adjacent_unseen_at() return frontier end
function mila_retreat_stair_route() return {move=step,dist=up_dist},step,up_dist end
function move_to() moved=true; return true end
function invisible_ambush_active() return false end
function should_rest() return true end
local long,wait=0,0
function long_rest() long=long+1 end
function wait_one_turn() wait=wait+1 end
local flying=false
you.flying=function() return flying end
function update_goal() mb.want_goal_update=false end
function can_drink() return true end
function mila_can_use_consumable(it) return it~=nil end
local drank
function drink_by_name(n) drank=n;return true end
function mb_diagnostic() end
function start() mb.automatic=true end
function stop() mb.automatic=false end
function mila_reserve_total() return 0 end
function best_move_towards_unexplored() return nil end
where="Lair:2"; where_branch="Lair";where_depth=2;goal_status="Mila readiness";goal_travel={}
mb={map_pos={x=0,y=0},position_is_safe=true,enemy_list={},danger_in_los=false}
c_persist={waypoints={},autoexplore={}}
branch_data={Elf={},Orc={},Snake={},Swamp={}}
'''
cases=r'''
supply(0,0,0,0,0)
eq(mila_branch_allowed("D"),true,"normal Dungeon unaffected")
eq(mila_branch_allowed("Snake"),false,"poison branch missing all supplies")
eq(mila_branch_allowed("Swamp"),false,"Swamp too")
eq(mila_branch_allowed("Spider"),false,"Spider too")
eq(mila_branch_allowed("Shoals"),false,"escape reserve needed even without poison")
eq(mila_progression_next(),"Mila readiness","no rune-lock or suiciding if no eligible branch")
supply(2,2,1,1,0)
eq(mila_branch_allowed("Snake"),false,"no poison protection")
eq(mila_branch_allowed("Shoals"),true,"Shoals is viable")
found.Shoals=true
eq(mila_progression_next(),"Shoals:1--1","pick actually eligible alternate")
poison=1
eq(mila_branch_allowed("Snake"),true,"permanent poison resist plus escape composite")
temporary=true; permanent=0
eq(mila_branch_allowed("Snake"),false,"temporary buff not permanent")
permanent=1
eq(mila_branch_allowed("Snake"),true,"permanent item still counts during resistance buff")
temporary=false;permanent=0;poison=0
supply(2,3,1,1,2)
eq(mila_branch_allowed("Snake"),true,"two temporary doses + three curing + healing/escape")
supply(2,2,1,1,2)
eq(mila_branch_allowed("Snake"),false,"too few antidotes for potion-only strategy")
poison=1;c_persist.mila_branch_quarantine={Snake={turn=900}}
eq(mila_branch_allowed("Snake"),false,"recent abort needs bigger reserve")
supply(3,3,2,1,2)
eq(mila_branch_allowed("Snake"),true,"restocked after abort")
c_persist.mila_branch_quarantine.Snake.turn=1001
supply(2,2,1,1,0)
eq(mila_branch_allowed("Snake"),true,"future hazard not considered")
poison=0
eq(mila_rune_entry_allowed("Snake",1),false,"actual entry checks")
where="Snake:2";where_branch="Snake";where_depth=2
eq(mila_rune_entry_allowed("Snake",1),true,"ascending within blocked branch unrestricted")
eq(mila_rune_entry_allowed("Snake",3),false,"cannot deepen blocked branch")
eq(mila_rune_entry_allowed("Lair",2),true,"evacuate freely")
where="Orc:2";where_branch="Orc";where_depth=2
c_persist={waypoints={["Elf:1"]=0},autoexplore={["Elf:1"]=4}}
current={feat=3,safe=true,threat=2};landing={feat=3,safe=true,threat=0}
eq(mila_known_downstairs_destination("enter_elf"),"Elf:1","cleared known branch allowed")
c_persist.autoexplore["Elf:1"]=3
eq(mila_known_downstairs_destination("enter_elf"),nil,"partly explored destination not enough")
c_persist.autoexplore["Elf:1"]=4;landing.threat=1
eq(mila_known_downstairs_destination("enter_elf"),nil,"dangerous remembered landing rejected")
landing.threat=0; c_persist.waypoints["Elf:1"]=nil
eq(mila_known_downstairs_destination("enter_elf"),nil,"unvisited branch rejected")
c_persist.waypoints["Elf:1"]=0;c_persist.mila_named_floor_hazards={["Elf:1"]={Mara={turn=990}}}
eq(mila_known_downstairs_destination("enter_elf"),nil,"named hazard at destination")
c_persist.mila_named_floor_hazards["Elf:1"].Mara.turn=1001
eq(mila_known_downstairs_destination("enter_elf"),"Elf:1","future threat ignored")
eq(mila_known_downstairs_destination("escape_hatch_down"),nil,"one-way hatch never preferred")
where="Lair:2";where_branch="Lair";where_depth=2
c_persist={waypoints={["Lair:3"]=1},autoexplore={["Lair:3"]=4}}
current={feat=4,safe=true,threat=2};landing={feat=4,safe=true,threat=0}
eq(mila_known_downstairs_destination("stone_stairs_down_i"),"Lair:3","known paired stair")
landing.feat=3
eq(mila_known_downstairs_destination("stone_stairs_down_i"),nil,"untraversed paired stair rejected")
landing.feat=4
mb.danger_in_los=true
eq(plan_mila_known_exit_now(),true,"take known safe downstairs immediately")
ok(descended,"go_downstairs used")
eq(mb.mila_known_escape_pending.to,"Lair:3","pending record exact destination")
mila_record_transition(turn)
turn=1001;where="Lair:3";where_branch="Lair";where_depth=3;feat="stone_stairs_up_i";mb.danger_in_los=false
mila_record_transition(turn)
eq(c_persist.mila_known_escape.to,"Lair:3","confirmed actual arrival")
eq(c_persist.mila_stair_transitions["Lair:2:stone_stairs_down_i"].safe,true,"paired observed crossing")
ok(mila_recent_reverse_escape("Lair:2"),"reverse route remembered")
eq(mila_retreat_stair_allowed(feat),false,"immediate unsafe reverse prohibited")
hp=20;eq(mila_retreat_stair_allowed(feat),true,"critical last-resort reverse still allowed")
hp=139;turn=1027;where="Lair:2";where_branch="Lair";where_depth=2;mb.danger_in_los=true;feat="floor"
moved=false;eq(plan_mila_known_exit_retreat(),true,"prefer shorter known lower exit")
ok(moved,"validated move")
turn=1031;up_dist=1;eq(plan_mila_known_exit_retreat(),false,"nearby upstairs takes priority")
up_dist=6;frontier=true;eq(plan_mila_known_exit_retreat(),false,"no unknown frontier during escape")
frontier=false;mb.danger_in_los=false;eq(plan_mila_known_exit_retreat(),false,"no emergency excursion while safe")
local o={danger=true,count=1,ratio=1,near=0,ranged=1,control=0,loss=0,named_abort=true,poison_danger=true}
eq(mila_retreat_severity(o),3,"Aizul unprotected early critical retreat")
o.poison_danger=false;eq(mila_retreat_severity(o),2,"named emergency early commitment")
o.named_abort=false;eq(mila_retreat_severity(o),1,"healthy normal lone shooter not forced flee")
o.nikola_unprotected=true;o.nikola_protection_available=true
eq(mila_retreat_severity(o),1,"healthy Nikola encounter with available protection can prepare")
o.nikola_protection_available=false;eq(mila_retreat_severity(o),2,"unprotected Nikola prompts early retreat")
o.nikola_protection_available=true;o.ratio=0.65;eq(mila_retreat_severity(o),2,"damaged unprotected Nikola encounter commits retreat")
o.ratio=0.55;eq(mila_retreat_severity(o),3,"severely injured Nikola encounter critical")
o.nikola_unprotected=false;o.nikola_visible=true;o.scarce=true;o.ratio=0.84
eq(mila_retreat_severity(o),2,"protected but scarce Nikola encounter retreats before HP collapse")
o.ratio=0.55;eq(mila_retreat_severity(o),3,"protected scarce Nikola at low HP critical")
o.scarce=false;o.ratio=1;eq(mila_retreat_severity(o),1,"healthy protected Nikola with supplies not automatically fleeing")
o={danger=true,count=6,ratio=0.88,near=1,ranged=5,control=3,loss=0,orc_casters=3,far_stairs=true}
eq(mila_retreat_severity(o),2,"healthy multi-sorcerer pack early commitment")
o.ratio=0.74;eq(mila_retreat_severity(o),3,"multi-sorcerer pack critical before HP collapse")
o.ratio=0.95;o.count=2;o.orc_casters=1;o.control=1;o.ranged=1
eq(mila_retreat_severity(o),1,"lone sorcerer plus minor enemy not automatically forced flee")
o.danger=false;o.count=6;o.orc_casters=3
eq(mila_retreat_severity(o),1,"no retreat without visible danger")

supply(0,0,0,0,1);poison=0;mb.danger_in_los=true;mb.enemy_list={{name=function()return "Aizul"end}}
eq(plan_mila_poison_protection(),true,"early resistance against poison attacker")
eq(drank,"resistance","correct potion")
poison=1;eq(plan_mila_poison_protection(),false,"do not waste resistance")
poisoned=true;survival=-4;eq(plan_long_rest(),false,"no interrupted long rest when lethally poisoned")
eq(plan_rest_one_turn(),false,"no passive wait against visible enemy")
mb.danger_in_los=false;mb.enemy_list={};eq(plan_rest_one_turn(),true,"safe single-turn regeneration only if nothing else")
eq(wait,1,"one wait, not long rest")
poisoned=false;eq(plan_long_rest(),true,"ordinary resting retained")
eq(long,1,"long rest ordinary")
c_persist={mila_branch_quarantine={Snake={turn=1032},Swamp={turn=1000}},
 mila_supply_shops={future={turn=1040},old={turn=20}},mila_seen_threats={A={f={turn=1032},b={turn=1030}}},
 mila_stair_retries={foo={last=1032},bar={last=900}},mila_known_escape={arrived=1032}}
mila_prune_future_memory()
eq(c_persist.mila_branch_quarantine.Snake,nil,"remove future unique record on rollback")
ok(c_persist.mila_branch_quarantine.Swamp,"valid memory retained")
eq(c_persist.mila_supply_shops.future,nil,"future shop state removed")
ok(c_persist.mila_supply_shops.old,"valid shop kept")
eq(c_persist.mila_seen_threats.A.f,nil,"future position removed")
ok(c_persist.mila_seen_threats.A.b,"valid threat retained")
eq(c_persist.mila_stair_retries.foo,nil,"future stair failure removed")
eq(c_persist.mila_known_escape,nil,"future escape removed")
mb.automatic=true;mb.last_plan="test";local state={stage=2};mb.mila_committed_retreat=state
startstop();eq(mb.automatic,false,"F6 pauses");eq(mb.mila_pause.turn,turn,"pause captures turn")
startstop();eq(mb.automatic,true,"F6 resumes");eq(mb.mila_committed_retreat,state,"retreat intent preserved");eq(mb.mila_pause,nil,"pause marker cleared")
poison=0;supply(0,0,0,0,0)
eq(mila_resupply_poison_shortage(),true,"poison supplies drive shopping even before endgame")
eq(mila_supply_priority("potion","resistance"),3.5,"temporary poison protection given early priority")
supply(2,3,2,0,2);eq(mila_resupply_poison_shortage(),false,"temporary reserve sufficient")
supply(0,0,0,0,0);found.Shoals=nil;goal_status="Mila readiness";goal_travel={want_go=false};mb.automatic=true
eq(plan_mila_readiness_progress(),true,"exhausted preparation grants calculated risk")
eq(mb.automatic,true,"no automatic stop")
local picked=c_persist.mila_risk_commit.branch
ok(mila_branch_allowed(picked),"risk permission for chosen branch")
eq(mila_rune_entry_allowed(picked,1),true,"entry guard agrees")
eq(mila_branch_readiness(picked),false,"risk permission does not fake readiness")
local other=picked=="Snake" and "Swamp" or "Snake"
eq(mila_branch_allowed(other),false,"not an indiscriminate relaxation")
ok(mila_progression_next()~="Mila readiness","real target after exhaustion")
found.Shoals=true;supply(2,2,1,1,0)
local target,chosen=mila_choose_rune_goal_by_danger(true)
eq(chosen,"Shoals","truly ready branch still outranks calculated risk")
found.Shoals=nil;supply(0,0,0,0,0)
c_persist.mila_risk_commit.turn=turn+1
mila_prune_future_memory();eq(c_persist.mila_risk_commit,nil,"future risk commitment pruned on rollback")
c_persist.mila_deferred_floors={[where]={turn=turn,flight=false}}
ok(mila_floor_deferred(where_branch,where_depth),"separate deferred floor record")
flying=true;eq(not mila_floor_deferred(where_branch,where_depth),true,"flight invalidates prior deferral")
flying=false;c_persist.mila_deferred_floors[where].turn=turn+1
mila_prune_future_memory();eq(c_persist.mila_deferred_floors[where],nil,"future deferral pruned")
runes=1;goal_branch="Vaults";goal_depth=5;eq(mila_vaults5_entry_ready(),true,"no invented two-rune entry lock")
runes=0;eq(mila_vaults5_entry_ready(),false,"actual Vaults rune lock remains")
goal_status="D:1";mb.automatic=true;immobile=true;turn=turn+1
local prevwait=wait
eq(mila_autonomous_continue(),true,"immobilised final fallback consumes a checked turn")
eq(wait,prevwait+1,"one wait, not pause")
eq(mb.automatic,true,"fallback remains automatic")
eq(mila_autonomous_continue(),false,"one fallback attempt per turn")
immobile=false
where="Snake:1";where_branch="Snake";where_depth=1;turn=1200
c_persist={waypoints={},autoexplore={}}
mb.danger_in_los=true;mb.enemy_list={{name=function()return "Aizul"end}}
current={feat=3,safe=true};landing={feat=0};feat="stone_stairs_down_i"
up_dist=60;poison=0;poisoned=false;hp=86
supply(0,0,0,0,0)
eq(plan_mila_last_exit_descent(),true,"Aizul with no resist, 60% HP and distant upstairs: last exit")
ok(mb.mila_known_escape_pending.uncertain,"last exit not recorded as safe")
turn=1201;hp=139;eq(plan_mila_last_exit_descent(),false,"healthy no risky blind descent")
hp=50;up_dist=1;eq(plan_mila_last_exit_descent(),false,"nearby good upstairs preferred")
up_dist=60;landing={feat=3,safe=false};eq(plan_mila_last_exit_descent(),false,"no known dangerous landing")
landing={feat=0};feat="enter_elf";down_dist=1;eq(plan_mila_last_exit_descent(),false,"unknown branch not a last exit")
feat="escape_hatch_down";eq(plan_mila_last_exit_descent(),false,"no one-way hatch")
feat="stone_stairs_down_i";where="Zot:4";where_branch="Zot";where_depth=4
eq(plan_mila_last_exit_descent(),false,"no emergency entry into Zot:5")
where="Snake:1";where_branch="Snake";where_depth=1
supply(1,0,0,0,0);eq(plan_mila_last_exit_descent(),false,"usable heal takes precedence")
supply(0,0,0,0,0);feat="floor";down_dist=0;moved=false
eq(plan_mila_last_exit_descent(),true,"one checked step to last exit")
ok(moved,"approach one step only")
where="Snake:1";where_branch="Snake";where_depth=1;turn=1300
c_persist={mila_risk_commit={branch="Snake",turn=1290},waypoints={},autoexplore={}}
mb.danger_in_los=true;feat="exit_snake"
mila_record_transition(turn)
turn=1301;where="Lair:2";where_branch="Lair";where_depth=2;feat="enter_snake";mb.danger_in_los=false
mila_record_transition(turn)
eq(c_persist.mila_risk_commit,nil,"actual emergency branch exit releases risk choice")
eq(c_persist.mila_risk_attempts.Snake.count,1,"actual failed attempt recorded")
supply(0,0,0,0,0);found.Shoals=nil
local _,retrybranch=mila_choose_rune_goal_by_danger(true)
eq(retrybranch,"Swamp","dangerous failed risky branch demoted")
print("PASS "..n.." readiness, route, memory, pause and poison assertions")
'''
(d/"regression.lua").write_text(harness+"\n"+"\n".join(src)+"\n"+cases)
