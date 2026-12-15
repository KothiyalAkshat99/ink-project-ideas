;; ABI v2 house plugin: in article bodies and paragraphs (block kinds 0 and 1), "이 조" -> "제N조" / "제N조의M".
(module
  (import "lx" "article_number" (func $num (result i32)))
  (import "lx" "article_branch" (func $branch (result i32)))
  (import "lx" "block_kind" (func $kind (result i32)))
  (memory (export "memory") 2)
  (global $heap (mut i32) (i32.const 1024))
  (func (export "lx_abi_version") (result i32) (i32.const 2))
  (func $alloc (export "alloc") (param $n i32) (result i32)
    (local $p i32)
    (local.set $p (global.get $heap))
    (global.set $heap (i32.add (global.get $heap) (local.get $n)))
    (if (i32.gt_u (global.get $heap) (i32.mul (memory.size) (i32.const 65536)))
      (then (drop (memory.grow (i32.add (i32.div_u (i32.sub (global.get $heap) (i32.mul (memory.size) (i32.const 65536))) (i32.const 65536)) (i32.const 1))))))
    (local.get $p))
  ;; write decimal n at out+o, return new o
  (func $dec (param $out i32) (param $o i32) (param $n i32) (result i32)
    (local $d i32) (local $tmp i32) (local $k i32)
    ;; digits reversed into scratch at 16..
    (local.set $k (i32.const 0))
    (loop $dig
      (i32.store8 (i32.add (i32.const 16) (local.get $k)) (i32.add (i32.const 48) (i32.rem_u (local.get $n) (i32.const 10))))
      (local.set $k (i32.add (local.get $k) (i32.const 1)))
      (local.set $n (i32.div_u (local.get $n) (i32.const 10)))
      (br_if $dig (i32.gt_u (local.get $n) (i32.const 0))))
    (loop $cp
      (local.set $k (i32.sub (local.get $k) (i32.const 1)))
      (i32.store8 (i32.add (local.get $out) (local.get $o)) (i32.load8_u (i32.add (i32.const 16) (local.get $k))))
      (local.set $o (i32.add (local.get $o) (i32.const 1)))
      (br_if $cp (i32.gt_u (local.get $k) (i32.const 0))))
    (local.get $o))
  (func $put3 (param $out i32) (param $o i32) (param $b0 i32) (param $b1 i32) (param $b2 i32) (result i32)
    (i32.store8 (i32.add (local.get $out) (local.get $o)) (local.get $b0))
    (i32.store8 offset=1 (i32.add (local.get $out) (local.get $o)) (local.get $b1))
    (i32.store8 offset=2 (i32.add (local.get $out) (local.get $o)) (local.get $b2))
    (i32.add (local.get $o) (i32.const 3)))
  (func (export "transform") (param $ptr i32) (param $len i32) (result i64)
    (local $out i32) (local $i i32) (local $o i32) (local $a i32) (local $k i32)
    (local.set $k (call $kind))
    (local.set $out (call $alloc (i32.add (i32.mul (local.get $len) (i32.const 2)) (i32.const 64))))
    (block $done
      (loop $next
        (br_if $done (i32.ge_u (local.get $i) (local.get $len)))
        (local.set $a (i32.add (local.get $ptr) (local.get $i)))
        (if (i32.and
              (i32.le_u (local.get $k) (i32.const 1))
              (i32.and
                (i32.le_u (i32.add (local.get $i) (i32.const 7)) (local.get $len))
                (i32.and
                  (i32.and
                    (i32.eq (i32.load8_u (local.get $a)) (i32.const 0xEC))
                    (i32.and (i32.eq (i32.load8_u offset=1 (local.get $a)) (i32.const 0x9D))
                             (i32.eq (i32.load8_u offset=2 (local.get $a)) (i32.const 0xB4))))
                  (i32.and
                    (i32.eq (i32.load8_u offset=3 (local.get $a)) (i32.const 0x20))
                    (i32.and
                      (i32.eq (i32.load8_u offset=4 (local.get $a)) (i32.const 0xEC))
                      (i32.and (i32.eq (i32.load8_u offset=5 (local.get $a)) (i32.const 0xA1))
                               (i32.eq (i32.load8_u offset=6 (local.get $a)) (i32.const 0xB0))))))))
          (then
            ;; 제 = EC A0 9C, 조 = EC A1 B0, 의 = EC 9D 98
            (local.set $o (call $put3 (local.get $out) (local.get $o) (i32.const 0xEC) (i32.const 0xA0) (i32.const 0x9C)))
            (local.set $o (call $dec (local.get $out) (local.get $o) (call $num)))
            (local.set $o (call $put3 (local.get $out) (local.get $o) (i32.const 0xEC) (i32.const 0xA1) (i32.const 0xB0)))
            (if (i32.gt_u (call $branch) (i32.const 0))
              (then
                (local.set $o (call $put3 (local.get $out) (local.get $o) (i32.const 0xEC) (i32.const 0x9D) (i32.const 0x98)))
                (local.set $o (call $dec (local.get $out) (local.get $o) (call $branch)))))
            (local.set $i (i32.add (local.get $i) (i32.const 7))))
          (else
            (i32.store8 (i32.add (local.get $out) (local.get $o)) (i32.load8_u (local.get $a)))
            (local.set $o (i32.add (local.get $o) (i32.const 1)))
            (local.set $i (i32.add (local.get $i) (i32.const 1)))))
        (br $next)))
    (i64.or (i64.shl (i64.extend_i32_u (local.get $out)) (i64.const 32)) (i64.extend_i32_u (local.get $o))))
)
