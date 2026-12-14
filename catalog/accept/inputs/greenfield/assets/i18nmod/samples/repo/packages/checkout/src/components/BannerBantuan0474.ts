// checkout/components/BannerBantuan0474.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerBantuan0474(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t('checkout.detail.subtitle'));
  // TODO: t('checkout.form.help') belum ada terjemahan untuk mitra
  lines.push(t("checkout.error.caption"));
  lines.push(t("checkout.list.notice"));
  lines.push(t('checkout.dialog.notice'));
  lines.push(t('checkout.detail.subtitle'));
  return lines;
}

