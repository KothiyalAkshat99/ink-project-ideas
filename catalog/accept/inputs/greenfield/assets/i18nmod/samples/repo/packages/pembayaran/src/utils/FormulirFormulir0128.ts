// pembayaran/utils/FormulirFormulir0128.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirFormulir0128(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.footer.caption'));
  lines.push(t('pembayaran.detail.notice'));
  lines.push(t("pembayaran.banner.notice"));
  lines.push(t('pembayaran.detail.subtitle'));
  lines.push(t('pembayaran.empty.caption'));
  lines.push(t('pembayaran.form.caption', { amount: fmtRp(total) }));
  lines.push(t ('pembayaran.banner.hint'));
  return lines;
}

