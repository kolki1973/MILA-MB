"""Test coordinated ancestor name changes against the actual MB functions."""
from pathlib import Path
import re, subprocess, tempfile
s=(Path(__file__).resolve().parents[1]/"mb.lua").read_text()
names=["Monster:ignores_player_projectiles","check_named_ancestor","plan_recall_ancestor","plan_ancestor_identity"]
extracted=[]
for name in names:
    m=re.search(r"^function "+re.escape(name)+r"\([^\n]*\).*?^end\n",s,re.M|re.S)
    assert m, name
    extracted.append(m.group())
assignment=re.search(r'^const\.ancestor_name\s*=\s*"[^"]+"',s,re.M).group()
harness=r'''
local const={}
local mb={los_radius=7}
local god="Okawaru"
local invoked={}
local can_recall=true
local did_ancestor_identity=false
local Monster={}
local function mk(name,summoned)
    return setmetatable({
        name=function()return name end,
        is=function(_,flag)return flag=="summoned" and summoned end,
        holiness=function()return "natural" end,
        property_memo=function(_,_,f)return f()end,
    },{__index=Monster})
end
local ally=mk("kolki the ancestor",true)
local other=mk("random bat",true)
local visible={ally}
local you={god=function()return god end}
local function contains_string_in(name,list)
    for _,v in ipairs(list)do if string.find(name,v,1,true)then return true end end
    return false
end
local function check_allies(radius,filter)
    assert(radius==7)
    for _,a in ipairs(visible)do if filter(a)then return true end end
    return false
end
local function can_invoke()return true end
local function can_recall_ancestor()return can_recall end
local function use_ability(ability,keys,muted)
    invoked[#invoked+1]={ability,keys,muted}
    return true
end
'''
cases=r'''
local count=0
local function check(v,msg)assert(v,msg);count=count+1 end
check(not plan_ancestor_identity(),"Okawaru identity must not invoke")
check(not plan_recall_ancestor(),"Okawaru recall must not invoke")
check(not ally:ignores_player_projectiles(),"Other god no ancestor exception")
god="Hepliaklqana"
check(ally:ignores_player_projectiles(),"Named ancestor projectile handling")
check(not other:ignores_player_projectiles(),"Unrelated ally unaffected")
check(check_named_ancestor(7),"Ancestor found")
visible={other}
check(not check_named_ancestor(7),"Unrelated ally not mistaken for ancestor")
check(not plan_recall_ancestor(),"No recall for unrelated ally")
visible={ally}
check(plan_recall_ancestor(),"Named ancestor recall")
check(invoked[#invoked][1]=="Recall Ancestor","Correct recall ability")
check(plan_ancestor_identity(),"Name assignment")
check(invoked[#invoked][1]=="Ancestor Identity","Correct identity ability")
check(invoked[#invoked][2]==string.rep("\b",15)..const.ancestor_name.."\ra","Consistent typing and named-ancestor match")
check(not plan_ancestor_identity(),"One identity action per session")
print("PASS "..count.." ancestor naming and god-isolation assertions")
'''
with tempfile.TemporaryDirectory() as td:
    path=Path(td)/"test.lua"
    path.write_text(harness+"\n"+assignment+"\n"+"\n".join(extracted)+"\n"+cases)
    subprocess.run(["luajit",str(path)],check=True)
