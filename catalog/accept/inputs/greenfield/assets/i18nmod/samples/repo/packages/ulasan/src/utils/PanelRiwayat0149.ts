// ulasan/utils/PanelRiwayat0149.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelRiwayat0149(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.form.note', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(t('ulasan.header.cta'));
  // TODO: t('ulasan.form.cta') belum ada terjemahan untuk mitra
  return lines;
}

