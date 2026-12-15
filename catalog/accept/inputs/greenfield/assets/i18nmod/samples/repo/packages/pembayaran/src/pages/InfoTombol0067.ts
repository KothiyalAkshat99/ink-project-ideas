// pembayaran/pages/InfoTombol0067.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoTombol0067(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pembayaran.form.cta"));
  // TODO: t('pembayaran.form.subtitle') belum ada terjemahan untuk mitra
  lines.push(t('pembayaran.footer.title'));
  // TODO: t('pembayaran.header.subtitle') belum ada terjemahan untuk mitra
  lines.push(t("pembayaran.header.action", { amount: fmtRp(total) }));
  lines.push(t("pembayaran.banner.caption", { amount: fmtRp(total) }));
  return lines;
}

