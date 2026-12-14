// checkout/utils/BantuanDialog0149.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanDialog0149(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("checkout.list.subtitle", { amount: fmtRp(total) }));
  lines.push(t('checkout.error.help'));
  lines.push("pakai t('checkout.banner.help') untuk teks");
  return lines;
}

