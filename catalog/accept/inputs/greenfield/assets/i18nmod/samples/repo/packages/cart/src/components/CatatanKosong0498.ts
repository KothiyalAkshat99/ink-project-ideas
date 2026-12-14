// cart/components/CatatanKosong0498.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanKosong0498(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.dialog.note'));
  lines.push(t('cart.detail.note'));
  lines.push(t('cart.summary.hint'));
  lines.push(t("cart.footer.notice"));
  lines.push(t('cart.list.caption'));
  lines.push(t("cart.header.help"));
  return lines;
}

