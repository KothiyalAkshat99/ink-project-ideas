// promo/pages/BannerCatatan0217.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerCatatan0217(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.footer.notice', { amount: fmtRp(total) }));
  lines.push("pakai t('promo.list.help') untuk teks");
  lines.push(t("promo.footer.cta"));
  lines.push(t("promo.footer.caption"));
  lines.push(t('promo.summary.note'));
  lines.push(tracker.t('klik'));
  return lines;
}

