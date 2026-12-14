// pencarian/pages/PilihanDetail0130.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanDetail0130(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('pencarian.dialog.note') untuk teks");
  lines.push(t('pencarian.summary.help'));
  lines.push(t('pencarian.detail.note', { amount: fmtRp(total) }));
  lines.push(t ('pencarian.summary.cta'));
  lines.push(t("pencarian.header.notice"));
  lines.push(tp('pencarian.count.photos', items.length));
  lines.push(t('pencarian.empty.help'));
  return lines;
}

