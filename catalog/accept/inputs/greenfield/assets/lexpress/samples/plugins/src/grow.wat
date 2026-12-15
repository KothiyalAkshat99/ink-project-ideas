;; From the intern's experiments: asks for 16 MiB more memory until refused, then traps.
(module
  (memory (export "memory") 1)
  (func (export "alloc") (param $n i32) (result i32) (i32.const 1024))
  (func (export "transform") (param $ptr i32) (param $len i32) (result i64)
    (loop $more
      (if (i32.eq (memory.grow (i32.const 256)) (i32.const -1))
        (then (unreachable)))
      (br $more))
    (i64.const 0))
)
