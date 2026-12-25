from pathlib import Path
import re
d=Path(__file__).resolve().parent
s=(d.parent/"mb.lua").read_text()
names="""mila_fast_pursuer_name mila_dancing_weapon_name mila_fast_pursuer mila_pursuit_observe plan_mila_pursuit_break
mila_blink_open_cell mila_blink_enemy_distance mila_blink_exit_routes mila_blink_route_bonus mila_blink_fuzzy_score plan_emergency_blink_escape
mila_emergency_descent_return mila_fear_invisibility_useful mila_plain_scarf mila_repulsion_preferred mila_repulsion_trade_allowed plan_mila_repulsion_gear""".split()
src=[]
for name in names:
 m=re.search(r'^function '+name+r'\([^\n]*\).*?^end\n',s,re.M|re.S)
 assert m,name
 src.append(m.group())
harness=r'''
local n=0
local function check(x,msg) n=n+1;assert(x,"FAIL "..msg);print("PASS "..msg) end
local t,hp,maxhp,damage,stepdist=100,40,75,2,12
local tx,ty,ex,ey=0,0,-1,0
local shots,wands,action=0,0,nil
local blocked,ally,can_see,pending=false,false,false,false
local worn,candidate=nil,nil
local function pos(x,y)return{x=x,y=y}end
const={origin=pos(0,0),gxm=80,attack={launcher=1},mila_auto_fear=false}
function position_sum(a,b)return pos(a.x+b.x,a.y+b.y)end
function position_difference(a,b)return pos(a.x-b.x,a.y-b.y)end
function positions_equal(a,b)return a.x==b.x and a.y==b.y end
function supdist(p)return math.max(math.abs(p.x),math.abs(p.y))end
function hash_position(p)return p.x*160+p.y end
function square_iter(p,r,center)
 local a={};for x=-r,r do for y=-r,r do if center or x~=0 or y~=0 then a[#a+1]=pos(p.x+x,p.y+y) end end end
 local i=0;return function()i=i+1;return a[i]end
end
function adjacent_iter(p,center)return square_iter(p,1,center)end
function player_move_delay()return 10 end
local foe={name=function()return "vampire mosquito" end,
 pos=function()return pos(ex,ey)end, distance=function()return supdist(pos(ex,ey))end,
 can_melee_at=function(_,p)return supdist(position_difference(p,pos(ex,ey)))<=1 end,
 damage_level=function()return damage end, is_ranged=function()return false end,
 is=function(_,flag)return flag=="see_invis" and can_see or false end,
 move_delay=function()return 6.7 end, player_can_attack=function()return not blocked end}
local far={name=function()return "centaur warrior" end,pos=function()return pos(-5,0)end,
 distance=function()return 5 end, can_melee_at=function(_,p)return supdist(position_difference(p,pos(-5,0)))<=1 end,
 is_ranged=function()return true end,is=function(_,flag)return flag=="see_invis" and can_see or false end}
where,where_branch,where_depth="D:8","D",8
mb={map_pos=pos(tx,ty),enemy_list={foe},danger_in_los=true,los_radius=7,position_is_safe=true}
you={turns=function()return t end,hp=function()return hp,maxhp end,confused=function()return false end,
 caught=function()return false end,teleporting=function()return pending end,hasted=function()return false end,
 invisible=function()return false end,status=function()return false end,berserk=function()return false end,
 extra_resistant=function()return false end,mesmerised=function()return false end,anchored=function()return false end,
 see_cell_no_trans=function()return true end}
function teleport_pending()return pending end
function mila_retreat_committed()return true end
function mila_retreat_stair_allowed()return true end
function feature_is_upstairs(f)return f=="up" end
function unable_to_use_stairs()return false end
function unable_to_move()return false end
view={feature_at=function()return "floor" end,withheld=function()return false end}
function mila_retreat_stair_route()return {},pos(1,0),stepdist end
function emergency_retreat_step_ok()return true end
function get_monster_at(p)for _,e in ipairs(mb.enemy_list)do if positions_equal(e:pos(),p) then return e end end end
function can_read()return true end
function can_drink()return true end
function can_haste()return false end
function find_item(c,sub)return {name=sub} end
function mila_can_use_consumable(i)return not not i end
function mila_fear_retreat_active()return false end
function dangerous_to_attack()return false end
function friendly_butterflies_visible()return ally end
function using_ranged_weapon()return true end
function unable_to_shoot()return false end
function get_attack()return {type=const.attack.launcher}end
function assess_ranged_target(a,p)if not blocked then return {pos=p,hit=1}end end
function shoot_launcher(p,aim)assert(aim and positions_equal(p,foe:pos()));shots=shots+1;return true end
function can_evoke()return true end
function count_charges(sub)return sub=="acid" and 3 or 0 end
function make_wand_attack()return {items={1}} end
function evoke_targeted_item(i,p,aim)assert(aim and positions_equal(p,foe:pos()));wands=wands+1;return true end
function say(msg)action=msg end
local function tick(move) t=t+1;if move then tx=tx+1 end;mb.map_pos=pos(tx,ty) end
check(mila_fast_pursuer_name("vampire mosquito"),"mosquito recognized")
check(mila_fast_pursuer({name=function()return "unknown fast"end,move_delay=function()return 7 end,is_ranged=function()return false end}),"observed fast enemy recognized")
check(not mila_fast_pursuer({name=function()return "slow"end,move_delay=function()return 10 end,is_ranged=function()return false end}),"normal speed not promoted")
check(not plan_mila_pursuit_break(),"no resource on first contact")
tick(true);check(not plan_mila_pursuit_break(),"one move still reassess")
tick(true);check(plan_mila_pursuit_break() and wands==1,"two failed separation steps -> validated wand")
tick(false);damage=3;check(plan_mila_pursuit_break() and wands==2,"damage progress permits immediate follow-up, no reset on stationary attack")
tick(false);damage=4;mb.enemy_list={foe,far};check(plan_mila_pursuit_break() and shots==1,"wounded fast enemy finished despite distant second enemy")
tick(false);check(plan_mila_pursuit_break() and shots==2,"second validated shot")
tick(false);check(not plan_mila_pursuit_break(),"two unproductive shots trigger replan")
tick(true);check(not plan_mila_pursuit_break(),"one more movement not enough to reset failed shots")
tick(true);mila_pursuit_observe();tick(true);check(plan_mila_pursuit_break(),"new failed retreat after three moves -> reassess")
tick(false);damage=5;stepdist=1;check(not plan_mila_pursuit_break(),"short stair escape beats a shot")
stepdist=12;tick(false);ally=true;check(not plan_mila_pursuit_break(),"friendly cover protected")
ally=false;pending=true;tick(false);check(not plan_mila_pursuit_break(),"no shot during pending teleport")
pending=false;tick(false);blocked=true;check(not plan_mila_pursuit_break(),"no invalid target")
blocked=false;mb.enemy_list={foe,far};ex=-1;ey=0;damage=2;tick(false);check(not plan_mila_pursuit_break(),"fresh crowd not used for reckless duel")
-- An emergency stair transition with the same animated weapon must not
-- reset the pursuit counter, unlike an unrelated floor or monster.
check(mila_dancing_weapon_name("dancing +6 long sword"),"actual animated weapon recognized")
check(mila_dancing_weapon_name("dancing -1 scimitar"),"negative enhancement recognized")
check(mila_dancing_weapon_name("dancing weapon"),"generic name recognized")
check(not mila_dancing_weapon_name("dancing foo"),"arbitrary name not recognized")
local original_name=foe.name
foe.name=function()return "dancing +6 long sword" end
mb.enemy_list={foe};where,where_depth="D:14",14;t=200;hp=50;damage=3;mb.mila_close_pursuit=nil
mila_pursuit_observe();tick(true);mila_pursuit_observe();tick(true);local _,before=mila_pursuit_observe()
c_persist={stair_escape_branch="D",stair_escape_depth=14,stair_escape_last_turn=t}
where,where_depth="D:13",13;tick(false);tick(false);hp=36;mb.map_pos=pos(20,21)
local _,after=mila_pursuit_observe()
check(after.moves>=2 and after.start_hp==before.start_hp,"stair follower retains prior movement and HP history")
check(action:find("followed upstairs",1,true)~=nil,"stair follower logged")
where,where_depth="D:12",12;tick(false);local _,unrelated=mila_pursuit_observe()
check(unrelated.moves==0,"unrelated floor cannot carry pursuit")
where,where_depth="D:14",14;tick(false);mila_pursuit_observe()
c_persist.stair_escape_last_turn=t-10;where,where_depth="D:13",13;tick(false)
local _,stale=mila_pursuit_observe();check(stale.moves==0,"stale escape does not carry pursuit")
foe.name=original_name;where,where_depth="D:8",8;mb.mila_close_pursuit=nil;c_persist=nil
-- Route map: viable corridor to east, west separated but blocked from exit.
mb.map_pos=pos(0,0);mb.enemy_list={};local stairs={pos(5,0)}
local cells={}
for x=-7,7 do for y=-3,3 do cells[hash_position(pos(x,y))]=true end end
for y=-3,3 do cells[hash_position(pos(0,y))]=nil end
function map_is_traversable_at(p)return cells[hash_position(p)] end
function map_is_unexcluded_at(p)return cells[hash_position(p)] end
function is_traversable_at(p)return map_is_traversable_at(p) end
function is_solid_at(p)return not map_is_traversable_at(p) end
function is_safe_at(p)return map_is_traversable_at(p) end
function mila_retreat_stair_positions()return stairs end
function mila_known_exit_intent()return false end
local routes=mila_blink_exit_routes(7)
check(routes[hash_position(pos(5,0))]==0,"known exit maps to zero")
check(routes[hash_position(pos(3,0))]==2,"checked corridor yields real route length")
check(routes[hash_position(pos(-3,0))]==nil,"wall-separated landing has no exit path")
check(mila_blink_route_bonus(pos(3,0),routes)>mila_blink_route_bonus(pos(-6,0),routes),"exit route beats map-isolated square")
cells[hash_position(pos(4,0))]=nil
routes=mila_blink_exit_routes(7)
check(routes[hash_position(pos(3,0))]==2,"can route around obstruction")
for y=-3,3 do cells[hash_position(pos(4,y))]=nil end
routes=mila_blink_exit_routes(7)
check(routes[hash_position(pos(3,0))]==nil,"no route through new wall")
for y=-3,3 do cells[hash_position(pos(4,y))]=true end
mb.enemy_list={far};routes=mila_blink_exit_routes(7)
check(routes[hash_position(pos(-5,0))]==nil,"monster square unavailable")
-- Blink selection itself: competing isolated west and safe east landing.
mb.enemy_list={foe};ex=0;ey=-1;hp=20;mb.emergency_blink_attempt_turn=nil
function mila_blink_target_range()return 7,false,7 end
local blink_target
function vector_move(p)blink_target=p;return "" end
function read_scroll_by_name(n,k)return true end
check(plan_emergency_blink_escape(false) and type(blink_target)=="table","blink with known map route")
check(blink_target.x>0,"blink chooses east route, not isolated maximum distance")
-- Invisibility: distance, known See Invisible, unsafe proximity and pending tele.
mb.enemy_list={far};hp=26
check(mila_fear_invisibility_useful({},7,0.34,true),"early emergency invis permits 34 percent when safe")
check(not mila_fear_invisibility_useful({},7,0.34),"ordinary fear invis unchanged")
check(not mila_fear_invisibility_useful({},3,0.6,true),"near exit no potion")
can_see=true;check(not mila_fear_invisibility_useful({},8,0.6,true),"enemy sees invisible, skip")
can_see=false;mb.enemy_list={foe};ex=1;ey=0
check(not mila_fear_invisibility_useful({},8,0.6,true),"adjacent enemy, skip")
mb.enemy_list={far};pending=true;check(not mila_fear_invisibility_useful({},8,0.6,true),"pending teleport, skip")
pending=false
-- Peaceful scarf change, preserving hard resistances and valuable properties.
local function scarf(n,p,v)return {name=function()return "a scarf of "..n end,is_identified=true,props=p,value=v}end
worn=scarf("resistance",{rF=1,rC=1},250);candidate=scarf("repulsion",{RMsl=1},350)
function mila_fire_build()return true end
local late,hard=false,false
function mila_fire_late_preparation()return late end
function invisible_ambush_active()return false end
function hp_is_full()return hp==maxhp end
function get_slot_item()return worn end
function item_is_unswappable()return false end
function can_swap_item()return true end
function item_property(p,i)return i and i.props[p] or 0 end
function player_property(p)return item_property(p,worn) end
function mila_preserves_branch_resistances()return not hard end
function mila_branch_resist_requirements()return hard and {rF=1} or {} end
function inventory_slot_iter()local done=false;return function()if not done then done=true;return candidate end end end
function armour_value(i)return i.value end
function item_letter(i)return "x" end
function magic(k)action=k end
hp=maxhp;mb.danger_in_los=false;mb.position_is_cloudy=false;mb.mila_resist_attempt=nil
check(plan_mila_repulsion_gear() and action=="Wx","repulsion equipped peacefully without large score loss")
check(not plan_mila_repulsion_gear(),"same turn swap blocked")
t=t+101;late=true;check(not plan_mila_repulsion_gear(),"late equipment keeps elemental preparation")
late=false;hard=true;check(not plan_mila_repulsion_gear(),"hard resistance floor preserved")
hard=false;worn.props.rPois=1;check(not plan_mila_repulsion_gear(),"sole poison resistance not sacrificed")
worn.props.rPois=nil;mb.danger_in_los=true;check(not plan_mila_repulsion_gear(),"no armor change in combat")
mb.danger_in_los=false;hp=40;check(not plan_mila_repulsion_gear(),"no swap before recovery")
check(not mila_repulsion_trade_allowed(candidate,worn),"generic optimizer must not undo early repulsion")
where_branch="Temple";check(not mila_repulsion_trade_allowed(candidate,worn),"no gratuitous reversal in Temple");where_branch="D"
late=true;check(mila_repulsion_trade_allowed(candidate,worn),"late resistance swap permitted")
late=false;hard=true;check(mila_repulsion_trade_allowed(candidate,worn),"required resistance swap permitted")
local yak={can_melee_at=function()return true end}
mb.enemy_list={yak,yak,yak,yak,yak};mb.danger_in_los=true
local origin={branch="D",depth=8,turn=t-2,near=2,foes=2}
check(mila_emergency_descent_return(origin,"D",8,4/86),"critical worse landing permits one return")
origin.returned=true;check(not mila_emergency_descent_return(origin,"D",8,4/86),"second return blocked")
origin.returned=false;check(not mila_emergency_descent_return(origin,"D",8,0.5),"normal injured landing does not ping-pong")
check(not mila_emergency_descent_return(origin,"D",7,4/86),"wrong staircase not authorized")
mb.enemy_list={yak,yak};check(not mila_emergency_descent_return(origin,"D",8,4/86),"landing no worse, stay")
mb.enemy_list={yak,yak,yak,yak,yak};origin.turn=t-6;check(not mila_emergency_descent_return(origin,"D",8,4/86),"late return not authorized")
print("ALL "..n.." TESTS PASSED")
'''
(d/"test.lua").write_text("\n".join(src)+"\n"+harness)

