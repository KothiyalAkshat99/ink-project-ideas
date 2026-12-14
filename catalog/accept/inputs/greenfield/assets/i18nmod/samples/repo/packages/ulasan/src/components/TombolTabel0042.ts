// ulasan/components/TombolTabel0042.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolTabel0042(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.footer.action', { amount: fmtRp(total) }));
  lines.push(t('ulasan.summary.action', { amount: fmtRp(total) }));
  lines.push(t('ulasan.dialog.subtitle', { amount: fmtRp(total) }));
  lines.push("pakai t('ulasan.footer.note') untuk teks");
  // TODO: t('ulasan.list.subtitle') belum ada terjemahan untuk mitra
  lines.push(t('ulasan.footer.help'));
  lines.push(t('ulasan.empty.note', { amount: fmtRp(total) }));
  return lines;
}

