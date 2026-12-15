// tracescope.h -- TandVy tracing macros (excerpt, src/common/tracing/)
// Owner: UI platform team. Copied here so I remember what the recorder writes.
//
// TRACE_SCOPE(cat, name[, args])   -> one "X" event written when the scope ends (ts = start, dur)
// TRACE_BEGIN(cat, name[, args])   -> "B" event; TRACE_END(cat, name[, args]) -> "E" event on the same thread
//                                     (used where a scope crosses functions, e.g. QRunnable::run in the search pool)
// TRACE_INSTANT(cat, name[, args]) -> "i" event, thread scope ("s":"t")
// TRACE_COUNTER(name, args)        -> "C" event (memory sampler, 1 Hz)
// TRACE_ASYNC_BEGIN/END(cat, name, id) -> "b"/"e" nestable async events; id is a per-process counter
//
// Timestamps: microseconds since the recording started (QElapsedTimer); otherData.trace_t0_ms holds the
// QElapsedTimer value in milliseconds when recording started, so other logs on that clock can be lined up.
// Each thread has its own buffer; buffers are appended to the file when they fill up or the recording stops,
// so the file is grouped by thread and is NOT sorted by ts.
//
// Input: an application-wide event filter writes TRACE_INSTANT("input", "InputEvent") with
//   args {type, key, text, seq, button, pos, delta} -- seq counts inputs from 1 per process.
// Frames: FrameClock thread writes TRACE_INSTANT("frame", "VSync") on every display refresh,
//   args.frame = refresh counter since the app started.
// Repaints: QWidget::update() -> TRACE_INSTANT("paint", "UpdateRequest", {widget});
//   QBackingStore::flush is wrapped as TRACE_SCOPE("present", "QBackingStore::flush").
//
// Categories used: input, model, layout, paint, present, qt, io, sql, frame, memory, debug

#pragma once
#include "tracescope/recorder.h"

#define TRACE_SCOPE(cat, name, ...) \
    ::tracescope::Scope TS_CONCAT(_trace_scope_, __LINE__)(cat, name, ##__VA_ARGS__)
#define TRACE_BEGIN(cat, name, ...)   ::tracescope::begin(cat, name, ##__VA_ARGS__)
#define TRACE_END(cat, name, ...)     ::tracescope::end(cat, name, ##__VA_ARGS__)
#define TRACE_INSTANT(cat, name, ...) ::tracescope::instant(cat, name, ##__VA_ARGS__)
#define TRACE_COUNTER(name, ...)      ::tracescope::counter(name, ##__VA_ARGS__)
#define TRACE_ASYNC_BEGIN(cat, name, id, ...) ::tracescope::asyncBegin(cat, name, id, ##__VA_ARGS__)
#define TRACE_ASYNC_END(cat, name, id, ...)   ::tracescope::asyncEnd(cat, name, id, ##__VA_ARGS__)
