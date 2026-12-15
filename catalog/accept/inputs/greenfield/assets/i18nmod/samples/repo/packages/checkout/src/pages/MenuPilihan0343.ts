// checkout/pages/MenuPilihan0343.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuPilihan0343(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.banner.note'));
  lines.push(t('checkout.empty.help'));
  lines.push(t('checkout.header.action'));
  lines.push(t('checkout.header.cta'));
  lines.push(t('checkout.footer.notice'));
  lines.push(tracker.t('klik'));
  // TODO: t('checkout.detail.title') belum ada terjemahan untuk mitra
  return lines;
}

