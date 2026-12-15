// cart/components/RingkasanKosong0180.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanKosong0180(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t('cart.list.notice'));
  lines.push(t("cart.detail.subtitle"));
  lines.push(t('cart.dialog.notice'));
  lines.push(t ('cart.header.cta'));
  lines.push(t('cart.banner.action'));
  lines.push(tracker.t('klik'));
  return lines;
}

