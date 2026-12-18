import test from 'node:test'
import assert from 'node:assert/strict'
import {transition as apply} from '../templates/transaction.mjs'
const start=apply({tag:'idle'},{type:'begin',id:'a'})
const unknown=apply(start,{type:'timeout',id:'a'})
test('timeout blocks a second attempt',()=>{assert.equal(unknown.tag,'uncertain');assert.equal(apply(unknown,{type:'begin',id:'b'}),unknown)})
test('ignore stale provider event',()=>assert.equal(apply(start,{type:'rejected',id:'b'}),start))
test('reconcile once',()=>{const result=apply(unknown,{type:'confirmed',id:'a',receipt:'R'});assert.equal(result.tag,'paid');assert.equal(apply(result,{type:'rejected',id:'a'}),result)})
test('retry after rejection',()=>assert.equal(apply(apply(start,{type:'rejected',id:'a'}),{type:'begin',id:'b'}).id,'b'))
