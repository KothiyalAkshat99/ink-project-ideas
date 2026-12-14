// checkout/utils/BannerRiwayat0005.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerRiwayat0005(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t('checkout.form.label'));
  lines.push("pakai t('checkout.list.title') untuk teks");
  lines.push(t('checkout.banner.action', { amount: fmtRp(total) }));
  lines.push(t('checkout.list.help'));
  lines.push(tracker.t('klik'));
  lines.push(t("checkout.footer.cta", { amount: fmtRp(total) }));
  return lines;
}

