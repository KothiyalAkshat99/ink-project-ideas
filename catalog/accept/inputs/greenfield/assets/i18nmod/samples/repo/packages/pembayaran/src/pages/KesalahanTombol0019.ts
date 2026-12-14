// pembayaran/pages/KesalahanTombol0019.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanTombol0019(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('pembayaran.form.caption') belum ada terjemahan untuk mitra
  lines.push(t("pembayaran.footer.title"));
  lines.push(t("pembayaran.banner.help"));
  lines.push(t('pembayaran.empty.notice', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.summary.subtitle', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.form.title'));
  return lines;
}

