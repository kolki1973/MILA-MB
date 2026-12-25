"""Regression coverage for current-floor verification and bounded stair routes."""
from pathlib import Path
import re, subprocess, tempfile
s=(Path(__file__).resolve().parents[1]/"mb.lua").read_text()
names="""mila_floor_route_kind mila_floor_route_state mila_floor_route_key
mila_floor_route_blocked mila_floor_route_abandon mila_floor_route_allowed
mila_travel_feature_reason mila_best_travel_feature_move
mila_local_dungeon_exploration_goal plan_dungeon_frontier_before_descent
plan_move_towards_destination update_move_destination update_goal_travel
finalize_depth_dir""".split()
code=[]
for name in names:
    m=re.search(r"^function "+name+r"\([^\n]*\).*?^end\n",s,re.M|re.S)
    assert m,name
    code.append(m.group())
harness=r'''
local n=0
abs=math.abs
local function check(x,msg) n=n+1;assert(x,"FAIL "..msg) end
local turn=100
local function pos(x,y)return{x=x,y=y}end
local dest,alternate=pos(5,5),pos(9,9)
local keys={}
local needs,unsafe,ambush,available=true,false,false,20
local travel_calls=0
local chosen_relaxed=nil
mb={map_pos=pos(1,1),position_is_safe=true}
where="D:2";where_branch="D";where_depth=2
goal_branch="D";goal_depth=2;goal_status="D:1-5"
c_persist={autoexplore={["D:2"]=0}}
const={autoexplore={needed=0,partial=1,full=4},dir={up=-1,down=1},explore={reachable=2,explored=3}}
you={turns=function()return turn end}
function say()end
function mila_autonomy_note()end
function magic(k) keys[#keys+1]=k end
function positions_equal(a,b)return a.x==b.x and a.y==b.y end
function debug_channel()return false end
function unable_to_move()return unsafe end
function dangerous_to_move()return unsafe end
function unable_to_travel()return unsafe end
function invisible_ambush_active()return ambush end
function free_inventory_slots()return available end
function mila_floor_requires_exploration()return needs end
function mila_floor_partial_verified()return not needs end
function in_portal()return false end
function in_branch()return false end
function is_portal_branch()return false end
function branch_found()return false end
function travel_destination()travel_calls=travel_calls+1;return{}end
function goal_travel_features()return nil end
function explored_level()return true end
function get_feature_map_positions()return{dest,alternate}end
function best_move_towards_positions(p)return p[1]end
function best_move_towards_features()return dest end
function best_move_towards(p,from,relaxed)chosen_relaxed=relaxed;return{move=pos(1,0),dest=p,safe=true}end
function move_towards_destination(p,d,r,relaxed)return mila_floor_route_allowed(d,r)end
function move_to()return true end
function hash_position(p)return p.x*100+p.y end
distance_maps={}
function count_stairs()return 3 end
function num_required_stairs(b,d,dir)check(d==2,"correct destination depth passed to stairs count");return 3 end
check(mila_local_dungeon_exploration_goal(),"current normal Dungeon goal recognized")
goal_status="Shopping";check(not mila_local_dungeon_exploration_goal(),"shopping excluded")
goal_status="God Okawaru";check(not mila_local_dungeon_exploration_goal(),"god goal excluded")
goal_status="D:1-5";mb.have_orb=true;check(not mila_local_dungeon_exploration_goal(),"Orb excluded")
mb.have_orb=false;mb.danger_in_los=true;check(not mila_local_dungeon_exploration_goal(),"combat excluded")
mb.danger_in_los=false;c_persist.supply_target_level=goal_status
check(not mila_local_dungeon_exploration_goal(),"explicit supply trip excluded")
c_persist.supply_target_level=nil
update_goal_travel()
check(not disable_autoexplore and not goal_travel.want_go and travel_calls==0,"unfinished local floor wins over stair finalization")
mb.move_destination=dest;mb.move_reason="goal"
check(plan_dungeon_frontier_before_descent() and keys[#keys]=="o","native exploration verifies own floor")
check(not mb.move_destination and not mb.move_reason,"clear stale goal before engine verification")
check(not plan_dungeon_frontier_before_descent() and #keys==1,"only one forced verify per turn")
turn=turn+1;needs=false
check(not plan_dungeon_frontier_before_descent(),"verified partial/full allows departure")
update_goal_travel()
check(travel_calls==1,"normal travel reinstated after verification")
needs=true;turn=turn+1;unsafe=true
check(not plan_dungeon_frontier_before_descent(),"unsafe movement not forced")
unsafe=false;ambush=true
check(not plan_dungeon_frontier_before_descent(),"invisible ambush not forced")
ambush=false;available=0
check(not plan_dungeon_frontier_before_descent(),"full inventory not forced")
available=20
check(mila_travel_feature_reason()=="travel_feature","peaceful stair reason")
check(mila_floor_route_allowed(dest,"travel_feature"),"first visit allowed")
check(mila_floor_route_allowed(dest,"travel_feature"),"same turn not counted twice")
turn=turn+1;mb.map_pos=pos(2,1)
check(mila_floor_route_allowed(dest,"travel_feature"),"outbound move")
turn=turn+1;mb.map_pos=pos(1,1)
check(mila_floor_route_allowed(dest,"travel_feature"),"second visit allowed")
turn=turn+1;mb.map_pos=pos(2,1)
check(mila_floor_route_allowed(dest,"travel_feature"),"second outbound move allowed")
turn=turn+1;mb.map_pos=pos(1,1);mb.move_destination=dest;mb.move_reason="travel_feature"
check(not mila_floor_route_allowed(dest,"travel_feature"),"third actual visit abandons looping stair")
check(mila_floor_route_blocked(dest,"travel_feature") and not mb.move_destination and mb.want_goal_update,"clear current stair and replan")
check(mila_best_travel_feature_move({"stone_stairs_down_i"},"travel_feature")==alternate,"alternative stair preferred")
mb.danger_in_los=true
check(mila_travel_feature_reason()=="goal" and mila_floor_route_allowed(dest,"travel_feature"),"emergency bypasses ordinary lock")
mb.danger_in_los=false;goal_status="Escape"
check(mila_travel_feature_reason()=="goal" and mila_best_travel_feature_move({},"goal")==dest,"orb escape bypasses ordinary filter")
goal_status="D:1-5";turn=turn+49
check(mila_floor_route_blocked(dest,"travel_feature"),"short cooldown retained")
turn=turn+1
check(not mila_floor_route_blocked(dest,"travel_feature") and mila_floor_route_allowed(dest,"travel_feature"),"stair reconsidered after 50 turns")
mb.move_destination=alternate;mb.move_reason="travel_feature";mb.mila_move_relaxed=false
check(plan_move_towards_destination() and not chosen_relaxed,"preserves safe route for subsequent steps")
mb.want_goal_update=true;update_move_destination()
check(not mb.move_destination and not mb.move_reason,"clears obsolete travel route on goal update")
mb.want_goal_update=false;mb.move_destination=dest;mb.move_reason="travel_feature";mb.map_pos=dest
check(mila_floor_route_state().routes[mila_floor_route_key(dest,"travel_feature")]~=nil,"previous visit tracked")
update_move_destination()
check(not mila_floor_route_state().routes[mila_floor_route_key(dest,"travel_feature")],"arrival resets visit history")
mila_floor_route_abandon(dest,"floor_frontier")
turn=turn+100
check(mila_floor_route_blocked(dest,"floor_frontier"),"existing frontier guard stays unchanged")
where="D:3";check(not mila_floor_route_blocked(dest,"floor_frontier"),"level change resets route state")
check(not finalize_depth_dir({branch="D",depth=2},1),"all required stairs recognized")
print("PASS "..n.." travel-loop assertions")
'''
with tempfile.TemporaryDirectory() as td:
    p=Path(td)/"test.lua"
    p.write_text("\n".join(code)+"\n"+harness)
    subprocess.run(["luajit",str(p)],check=True)
