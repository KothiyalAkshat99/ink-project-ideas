// pencarian/pages/MenuCatatan0439.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuCatatan0439(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp('pencarian.count.vouchers', items.length));
  // TODO: t('pencarian.banner.caption') belum ada terjemahan untuk mitra
  lines.push(t('pencarian.dialog.notice'));
  lines.push(t('pencarian.detail.note'));
  lines.push(t('pencarian.banner.caption', { amount: fmtRp(total) }));
  lines.push(t("pencarian.dialog.notice"));
  lines.push(t("pencarian.empty.cta"));
  return lines;
}

