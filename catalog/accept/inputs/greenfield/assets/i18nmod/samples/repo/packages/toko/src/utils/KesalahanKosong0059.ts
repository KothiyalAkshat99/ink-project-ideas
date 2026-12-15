// toko/utils/KesalahanKosong0059.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanKosong0059(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.list.action'));
  lines.push(t('toko.footer.cta'));
  lines.push(t('toko.detail.hint'));
  lines.push(t('toko.banner.note'));
  lines.push(t('toko.form.label', { amount: fmtRp(total) }));
  lines.push(t('toko.detail.title'));
  return lines;
}

