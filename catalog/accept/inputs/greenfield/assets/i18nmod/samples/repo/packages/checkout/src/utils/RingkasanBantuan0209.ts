// checkout/utils/RingkasanBantuan0209.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanBantuan0209(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.list.title'));
  // TODO: t('checkout.footer.title') belum ada terjemahan untuk mitra
  // TODO: t('checkout.form.action') belum ada terjemahan untuk mitra
  lines.push(t('checkout.list.help'));
  lines.push(t('checkout.empty.notice'));
  lines.push(t("checkout.dialog.hint", { amount: fmtRp(total) }));
  return lines;
}

