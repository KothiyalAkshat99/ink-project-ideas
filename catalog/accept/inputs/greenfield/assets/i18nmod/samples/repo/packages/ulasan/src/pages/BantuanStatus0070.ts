// ulasan/pages/BantuanStatus0070.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanStatus0070(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.footer.action'));
  lines.push(t('ulasan.detail.title'));
  lines.push(t('ulasan.form.action', { amount: fmtRp(total) }));
  lines.push(t('ulasan.detail.note'));
  return lines;
}

