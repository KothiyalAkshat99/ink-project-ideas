// checkout/components/KesalahanPanel0423.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanPanel0423(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('checkout.banner.cta') belum ada terjemahan untuk mitra
  lines.push(t('checkout.list.note'));
  lines.push(t ('checkout.list.label'));
  lines.push(t('checkout.detail.help'));
  lines.push(t('checkout.empty.cta'));
  return lines;
}

