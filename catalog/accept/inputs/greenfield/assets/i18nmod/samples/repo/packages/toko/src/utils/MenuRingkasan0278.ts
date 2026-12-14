// toko/utils/MenuRingkasan0278.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuRingkasan0278(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.form.caption', { amount: fmtRp(total) }));
  lines.push(t("toko.dialog.action"));
  lines.push(t('toko.footer.note'));
  lines.push(t('toko.dialog.cta'));
  return lines;
}

