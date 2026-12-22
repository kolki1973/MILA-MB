from pathlib import Path
import re, subprocess, tempfile
root=Path(__file__).resolve().parents[1]
s=(root/"mb.lua").read_text()
names="mila_forbidden_body_armour mila_actual_armour_multiplier mila_body_ac_estimate mila_body_armour_ac_loss mila_body_armour_trade_allowed mila_body_armour_improvement mila_try_body_armour_upgrade item_property linear_property_value".split()
chunks=[]
for name in names:
    m=re.search(r'^function '+name+r'\([^\n]*\).*?^end\n',s,re.M|re.S)
    assert m,name
    chunks.append(m.group())
harness=r'''
local n=0
local function check(x,msg) n=n+1;assert(x,"FAIL "..msg);print("PASS "..msg) end
local skill,ac,xl,hp,maxhp,turn=6.3,9,10,90,90,100
local retreat,pending,confused,hard=false,false,false,false
local race,background="Minotaur","Hunter"
local worn,candidate,action
local notes={}
mb={position_is_safe=true}
you={race=function()return race end,class=function()return background end,
 skill=function()return skill end,ac=function()return ac end,xl=function()return xl end,
 turns=function()return turn end,berserk=function()return false end,confused=function()return confused end}
crawl={take_note=function(msg)notes[#notes+1]=msg end}
function weapon_skill_uses_dex()return true end
function weapon_skill()return "Ranged Weapons" end
function make(name,base,plus,enc,props,typ)
 return {name=function()return name end,ac=base,plus=plus,encumbrance=enc,artefact=props~=nil,
  artprops=props,class=function()return "armour"end,subtype=function(full)return full==false and (typ or "leather armour") or "body"end,
  ego=function()return "normal"end,is_identified=true}
end
function armour_value(i)
 return 50*mila_body_ac_estimate(i)+55*item_property("Dex",i)+50*item_property("AC",i)+50*item_property("EV",i)
   +300*item_property("Regen",i)-(i.encumbrance>4 and 100 or 0)
end
function equip_is_valuable_unidentified(i)return not i.is_identified end
function item_is_unswappable(i)return i.unswappable end
function mila_preserves_branch_resistances()return not hard end
function mila_fire_build()return race=="Minotaur" and background=="Hunter" end
function invisible_ambush_active()return false end
function hp_is_full()return hp==maxhp end
function mila_retreat_committed()return retreat end
function teleport_pending()return pending end
function can_swap_item(i)return not i.unswappable end
function mila_hunter_gear_allowed(i)return not mila_forbidden_body_armour(i) end
function equipped_slot_iter()local once=false;return function()if not once then once=true;return worn end end end
function inventory_slot_iter()local once=false;return function()if not once then once=true;return candidate end end end
function item_letter(i)return "j"end
function magic(k)action=k end
function say(msg)end
worn=make("+1 ring mail",5,1,7,nil,"ring mail");worn.equipped=true
candidate=make("+1 leather armour of Theory {Dex+5}",3,1,4,{Dex=5})
check(math.abs(mila_body_armour_ac_loss(worn,candidate)-2.572727)<0.001,"real D9 base AC estimates")
check(mila_body_armour_trade_allowed(worn,candidate),"Theory passes bounded Dex/lightness trade")
check(mila_body_armour_improvement(worn,candidate)>150,"Theory wins complete valuation")
check(notes[1]:find("bounded Dex/lightness trade",1,true),"guard decision logged")
local count=#notes;mila_body_armour_improvement(worn,candidate);check(#notes==count,"comparison diagnostics deduplicated")
check(mila_try_body_armour_upgrade() and action=="Wj","safe upgrade uses verified W command")
check(not mila_try_body_armour_upgrade(),"100 turn retry guard")
turn=201;hp=50;check(not mila_try_body_armour_upgrade(),"no swap while injured")
hp=maxhp;retreat=true;check(not mila_try_body_armour_upgrade(),"no swap during retreat")
retreat=false;pending=true;check(not mila_try_body_armour_upgrade(),"no swap during teleport")
pending=false;confused=true;check(not mila_try_body_armour_upgrade(),"no swap while confused")
confused=false;mb.danger_in_los=true;check(not mila_try_body_armour_upgrade(),"no swap in combat")
mb.danger_in_los=false
local theory=candidate
local robe=make("+2 robe of disaster {Dex+10}",2,2,0,{Dex=10},"robe")
check(not mila_body_armour_trade_allowed(worn,robe),"robe remains forbidden")
local plain=make("+1 leather armour",3,1,4)
check(not mila_body_armour_trade_allowed(worn,plain),"ordinary AC downgrade remains blocked")
check(not mila_body_armour_trade_allowed(worn,make("Dex+3 leather",3,1,4,{Dex=3})),"small Dex gain not enough")
check(not mila_body_armour_trade_allowed(worn,make("Dex+9 weak armour",2,0,2,{Dex=9})),"large AC sacrifice remains blocked")
check(not mila_body_armour_trade_allowed(worn,make("Dex+5 medium armour",3,1,6,{Dex=5})),"insufficient lightness")
ac=6;check(not mila_body_armour_trade_allowed(worn,theory),"remaining AC floor protected");ac=9
theory.is_identified=false;check(not mila_body_armour_trade_allowed(worn,theory),"unknown artefact not granted exception");theory.is_identified=true
for _,prop in ipairs({"rF","rPois","rElec","Will","Regen","EV","Slay","Fly","RMsl"}) do
 worn.artefact=true;worn.artprops={[prop]=1}
 check(not mila_body_armour_trade_allowed(worn,theory),"preserve "..prop)
end
worn.artefact=false;worn.artprops=nil
hard=true;check(not mila_body_armour_improvement(worn,theory),"branch resistance guard remains");hard=false
theory.unswappable=true;check(not mila_body_armour_improvement(worn,theory),"fragile/draining candidate rejected");theory.unswappable=false
local art=make("+1 leather armour {Dex+5 AC+1}",3,1,4,{})
check(item_property("Dex",art)==5 and item_property("AC",art)==1,"public identified artefact fallback")
art.artprops={Dex=5,AC=1};check(item_property("Dex",art)==5 and item_property("AC",art)==1,"no double counting")
check(mila_body_armour_ac_loss(worn,art)<2,"explicit AC included in guard")
worn.equipped=false;theory.equipped=true
check(not mila_body_armour_improvement(theory,worn),"no back-and-forth to old ring mail")
local stronger=make("+5 ring mail",5,5,7,nil,"ring mail")
check(mila_body_armour_trade_allowed(theory,stronger),"strong future protection upgrade allowed to compete")
local upgraded=make("+4 leather armour {Dex+5}",3,4,4,{Dex=5})
check(mila_body_armour_improvement(theory,upgraded)>=150,"clearly better Dex armour still upgrades")
race="Human";check(mila_body_armour_trade_allowed(worn,robe),"other builds unchanged")
print("ALL "..n.." DEX ARMOUR TESTS PASSED")
'''
with tempfile.TemporaryDirectory() as td:
    p=Path(td)/"test.lua";p.write_text("\n".join(chunks)+"\n"+harness)
    subprocess.run(["luajit",str(p)],check=True)
