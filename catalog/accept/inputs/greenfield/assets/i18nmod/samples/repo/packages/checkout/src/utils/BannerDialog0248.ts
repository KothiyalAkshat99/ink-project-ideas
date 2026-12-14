// checkout/utils/BannerDialog0248.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerDialog0248(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.banner.cta'));
  lines.push("pakai t('checkout.list.hint') untuk teks");
  lines.push(t("checkout.form.hint"));
  lines.push(t('checkout.summary.subtitle', { amount: fmtRp(total) }));
  lines.push(tp("checkout.count.items", items.length));
  lines.push(t('checkout.empty.action'));
  lines.push(t('checkout.summary.hint'));
  return lines;
}

