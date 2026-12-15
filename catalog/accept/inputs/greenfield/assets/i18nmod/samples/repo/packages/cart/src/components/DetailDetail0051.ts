// cart/components/DetailDetail0051.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailDetail0051(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("cart.error.title"));
  // TODO: t('cart.error.subtitle') belum ada terjemahan untuk mitra
  lines.push(t("cart.list.title"));
  lines.push(t('cart.error.note'));
  lines.push(t('cart.form.hint'));
  return lines;
}

