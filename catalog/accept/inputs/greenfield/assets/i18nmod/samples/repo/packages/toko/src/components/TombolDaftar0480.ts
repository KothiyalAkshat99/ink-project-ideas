// toko/components/TombolDaftar0480.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolDaftar0480(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.detail.caption', { amount: fmtRp(total) }));
  lines.push(t("toko.header.caption"));
  lines.push(t("toko.footer.notice"));
  lines.push(t('toko.form.caption'));
  lines.push(t("toko.summary.subtitle"));
  lines.push(t('toko.summary.note'));
  return lines;
}

