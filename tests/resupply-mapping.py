"""Regression tests for shop mapping and bounded legacy stock migration."""
from pathlib import Path
import re, subprocess,tempfile
s=(Path(__file__).resolve().parents[1]/"mb.lua").read_text()
names="mila_shop_sorted_stock mila_shop_mapped_entries mila_shop_launcher_trial_base mila_shop_launcher_trial_needed mila_shop_supply_affordable mila_shop_eligible_priority".split()
code=[]
for n in names:
 m=re.search(r"^function "+n+r"\([^\n]*\).*?^end\n",s,re.M|re.S)
 assert m,n
 code.append(m.group())
h=r'''
local n=0
local function eq(a,b,msg) n=n+1; if a~=b then error(msg..": "..tostring(a).." != "..tostring(b),2) end end
local gold,xl,slots=1680,14,10
local weapon="shortbow"
local inv={}
you={gold=function() return gold end,xl=function() return xl end,turns=function() return 1000 end}
function mila_fire_build() return true end
function free_inventory_slots() return slots end
function get_weapon() return {subtype=function() return weapon end} end
function inventory_slot_iter() return ipairs_item(inv) end
function ipairs_item(t) local i=0;return function()i=i+1;return t[i] end end
items={index_to_letter=function(i) return string.char(97+i) end}
local function it(name,cls,sub,id)
 return {name=function()return name end,class=function()return cls end,subtype=function()return sub end,is_identified=id}
end
local blink=it("scroll of blinking","scroll","blinking",true)
local fear=it("scroll of fear","scroll","fear",true)
local poison=it("scroll of poison","scroll","poison",true)
local arb=it("arbalest","weapon","arbalest",false)
local axe=it("hand axe","weapon","hand axe",false)
local function row(item,price) return {item,price} end
local a=mila_shop_sorted_stock({row(blink,142),row(poison,60),row(blink,142),row(fear,60)})
eq(#a,4,"identical duplicate entries accepted")
eq(a[1].name,"scroll of blinking","alphabetical first blink")
eq(a[2].name,"scroll of blinking","identical second blink")
eq(a[3].name,"scroll of fear","same-price different name sorted")
eq(mila_shop_sorted_stock({row(blink,142),row(blink,143)}),nil,"ambiguous same-name different-price rejected")
local mapped=mila_shop_mapped_entries({row(axe,84),row(arb,210)})
eq(#mapped,1,"only visible high-tier launcher maps")
eq(mapped[1].keys,"/b","unique price order")
eq(mila_shop_mapped_entries({row(axe,210),row(arb,210)})[1],nil,"unidentified tied price rejected")
eq(mila_shop_launcher_trial_needed("arbalest",210),true,"affordable high-base trial")
eq(mila_shop_launcher_trial_needed("arbalest",351),false,"price cap")
eq(mila_shop_launcher_trial_needed("sling",15),false,"weak sling not speculative")
gold=300; eq(mila_shop_launcher_trial_needed("arbalest",210),false,"preserve emergency gold")
gold=1680; weapon="longbow";eq(mila_shop_launcher_trial_needed("arbalest",210),false,"existing strong base protected")
weapon="shortbow"; inv={arb};eq(mila_shop_launcher_trial_needed("arbalest",210),false,"already own alternate launcher")
inv={};slots=6;eq(mila_shop_launcher_trial_needed("arbalest",210),false,"leave inventory space")
slots=10;eq(mila_shop_supply_affordable("scroll","acquirement",780),true,"affordable acquirement")
eq(mila_shop_supply_affordable("scroll","acquirement",900),false,"acquirement price cap")
gold=850;eq(mila_shop_supply_affordable("scroll","acquirement",780),false,"acquirement leaves emergency reserve")
gold=1680
mb={};c_persist={};function parse_level_range(level) local b,d=level:match("^(%a+):(%d+)$");return b,tonumber(d) end
function mila_supply_priority(c,s) return s=="blinking" and 3 or s=="fear" and 5 or nil end
function mila_supply_purchase_needed(c,s) return mila_supply_priority(c,s)~=nil end
function mila_fire_late_preparation()return false end
function mila_shop_offer_priority(o) return mila_supply_priority(o.class,o.subtype) end
function mila_resupply_shortage()return true end
function count_item()return 0 end
local old={level="D:6",turn=100,known=true,mapped=true,status="no_useful",fire_scan_version=2,stock={{class="scroll",name="scroll of blinking",price=142,identified=true}},offers={}}
eq(mila_shop_eligible_priority("D:6:1",old,false),3,"old no-useful shop rechecked for present shortage")
old.mapping_version=3;eq(mila_shop_eligible_priority("D:6:1",old,false),nil,"do not repeat same migrated shop")
old.mapping_version=nil; old.level="D:14";eq(mila_shop_eligible_priority("D:14:1",old,false),nil,"no speculative plunge to deep dungeon")
old.level="D:8";old.mapped=false;old.stock={{class="weapon",name="arbalest",price=210,identified=false}}
eq(mila_shop_eligible_priority("D:8:1",old,false),9,"unmappable old shop revisited for known launcher base")
old.status="empty";eq(mila_shop_eligible_priority("D:8:1",old,false),nil,"sold-out shop not revisited")
print("PASS "..n.." shop mapping and resupply assertions")
'''
with tempfile.TemporaryDirectory() as d:
 p=Path(d)/"test.lua";p.write_text("\n".join(code)+"\n"+h)
 subprocess.run(["luajit",str(p)],check=True)
