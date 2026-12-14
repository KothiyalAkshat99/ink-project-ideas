// ulasan/utils/PanelRingkasan0344.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelRingkasan0344(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.empty.notice', { amount: fmtRp(total) }));
  lines.push(t('ulasan.summary.subtitle'));
  lines.push(t('ulasan.banner.help', { amount: fmtRp(total) }));
  lines.push("pakai t('ulasan.form.label') untuk teks");
  return lines;
}

