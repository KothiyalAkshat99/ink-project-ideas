// shared/pages/CatatanFormulir0280.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanFormulir0280(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.dialog.action'));
  lines.push(tracker.t('klik'));
  lines.push(t ('shared.form.hint'));
  // TODO: t('shared.list.hint') belum ada terjemahan untuk mitra
  lines.push(tp('shared.count.vouchers', items.length));
  lines.push(t('shared.banner.label'));
  lines.push(t('shared.summary.hint'));
  return lines;
}

