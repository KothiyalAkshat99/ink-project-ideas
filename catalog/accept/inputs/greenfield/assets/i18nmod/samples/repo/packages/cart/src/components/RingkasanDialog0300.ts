// cart/components/RingkasanDialog0300.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanDialog0300(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.footer.note'));
  lines.push(tracker.t('klik'));
  lines.push(t('cart.banner.help'));
  lines.push(t('cart.dialog.hint'));
  return lines;
}

