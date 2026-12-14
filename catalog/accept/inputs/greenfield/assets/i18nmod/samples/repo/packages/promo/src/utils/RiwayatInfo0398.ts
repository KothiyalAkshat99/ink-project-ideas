// promo/utils/RiwayatInfo0398.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatInfo0398(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.footer.help'));
  lines.push(t('promo.dialog.hint'));
  lines.push(t('promo.header.caption'));
  lines.push(t('promo.dialog.subtitle', { amount: fmtRp(total) }));
  return lines;
}

