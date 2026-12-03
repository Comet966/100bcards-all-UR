#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
把 100bcards 页面改成“抽到的角色全是 UR”的版本。
用法: python3 打补丁.py 原始页面.html 输出.html

改动只有一处：在 drawFromPack() 外面包一层 forceUR()，
把抽到的人物替换成游戏自己 UR 池里的历史人物（tier 4）。
其它逻辑（本地渲染、存档、图鉴、分享、商店、等级、连抽…）一概不动。
"""
import sys


def patch(html: str) -> str:
    start_marker = 'function drawFromPack(key,state=save.drama,lv=save.level.lv){'
    end_marker = '\n// Bookkeeping for one collected card;'

    assert html.count(start_marker) == 1, '找不到唯一的 drawFromPack 定义'
    i = html.find(start_marker)
    m = html.find(end_marker, i)
    assert m > i, '找不到 drawFromPack 之后的锚点'
    close = html.rfind('}', i, m)

    inner_start = 'function drawFromPackInner(key,state=save.drama,lv=save.level.lv){'
    html = html[:i] + inner_start + html[i + len(start_marker):close + 1] + html[close + 1:]

    i2 = html.find(inner_start)
    m2 = html.find(end_marker, i2)
    close2 = html.rfind('}', i2, m2)

    inject = """

/* ==== UR 版修改：所有抽到的角色都换成 UR 池里的历史人物（tier 4）==== */
let FORCE_UR_POOL=null;
function forceURPool(){
  if(!FORCE_UR_POOL){
    try{FORCE_UR_POOL=famousPackPool([4],null);}catch(e){FORCE_UR_POOL=[];}
  }
  return FORCE_UR_POOL;
}
// 卡包自带主题（女性包/儿童包/天才包…）时，优先抽符合主题的 UR；没有再退回全量 UR 池
function forceURCandidates(kind){
  const all=forceURPool();
  const f=kind&&kind.filter;
  if(!f)return all;
  const groups=kind&&kind.groups;
  const kept=all.filter(({identity})=>{
    try{if(groups&&!groups.includes(birthGroup(identity)))return false;}catch(e){}
    try{if(!filterAccepts(f,identity))return false;}catch(e){}
    return true;
  });
  return kept.length?kept:all;
}
function forceUR(person,kind){
  if(!person||person.tier===4)return person;
  try{
    const pool=forceURCandidates(kind);
    if(!pool||!pool.length)return person;
    for(let n=0;n<8;n++){
      const {identity,ages,months}=pool[Math.floor(Math.random()*pool.length)];
      let offset=Math.floor(Math.random()*months);
      const stage=ages.find(({span})=>{if(offset<span)return true;offset-=span;return false;});
      if(!stage)continue;
      const card=snapshot(identity,stage.start+offset);
      if(card&&card.tier===4)return card;
    }
  }catch(e){}
  return person;
}
function drawFromPack(key,state=save.drama,lv=save.level.lv){
  const got=drawFromPackInner(key,state,lv);
  if(!got)return got;
  return {...got,person:forceUR(got.person,packKind(key))};
}
/* ==== 修改结束 ==== */
"""
    return html[:close2 + 1] + inject + html[close2 + 1:]


if __name__ == '__main__':
    src, dst = sys.argv[1], sys.argv[2]
    with open(src, encoding='utf-8') as f:
        html = f.read()
    out = patch(html)
    with open(dst, 'w', encoding='utf-8') as f:
        f.write(out)
    print('已生成', dst, len(html), '->', len(out))
