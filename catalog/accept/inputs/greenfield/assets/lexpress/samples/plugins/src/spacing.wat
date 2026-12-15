;; ABI v1 house plugin: collapse runs of ASCII spaces, trim leading/trailing spaces.
(module
  (memory (export "memory") 2)
  (global $heap (mut i32) (i32.const 1024))
  (func $alloc (export "alloc") (param $n i32) (result i32)
    (local $p i32)
    (local.set $p (global.get $heap))
    (global.set $heap (i32.add (global.get $heap) (local.get $n)))
    (if (i32.gt_u (global.get $heap) (i32.mul (memory.size) (i32.const 65536)))
      (then (drop (memory.grow (i32.add (i32.div_u (i32.sub (global.get $heap) (i32.mul (memory.size) (i32.const 65536))) (i32.const 65536)) (i32.const 1))))))
    (local.get $p))
  (func (export "transform") (param $ptr i32) (param $len i32) (result i64)
    (local $out i32) (local $i i32) (local $o i32) (local $b i32) (local $prev i32)
    (local.set $out (call $alloc (local.get $len)))
    (local.set $prev (i32.const 1))
    (block $done
      (loop $next
        (br_if $done (i32.ge_u (local.get $i) (local.get $len)))
        (local.set $b (i32.load8_u (i32.add (local.get $ptr) (local.get $i))))
        (if (i32.eq (local.get $b) (i32.const 32))
          (then
            (if (i32.eqz (local.get $prev))
              (then
                (i32.store8 (i32.add (local.get $out) (local.get $o)) (i32.const 32))
                (local.set $o (i32.add (local.get $o) (i32.const 1)))))
            (local.set $prev (i32.const 1)))
          (else
            (i32.store8 (i32.add (local.get $out) (local.get $o)) (local.get $b))
            (local.set $o (i32.add (local.get $o) (i32.const 1)))
            (local.set $prev (i32.const 0))))
        (local.set $i (i32.add (local.get $i) (i32.const 1)))
        (br $next)))
    (if (i32.gt_u (local.get $o) (i32.const 0))
      (then
        (if (i32.eq (i32.load8_u (i32.add (local.get $out) (i32.sub (local.get $o) (i32.const 1)))) (i32.const 32))
          (then (local.set $o (i32.sub (local.get $o) (i32.const 1)))))))
    (i64.or (i64.shl (i64.extend_i32_u (local.get $out)) (i64.const 32)) (i64.extend_i32_u (local.get $o))))
)
