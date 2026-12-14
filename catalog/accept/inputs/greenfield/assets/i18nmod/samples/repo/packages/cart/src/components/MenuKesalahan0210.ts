// cart/components/MenuKesalahan0210.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuKesalahan0210(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("cart.banner.action"));
  lines.push(t("cart.summary.help", { amount: fmtRp(total) }));
  lines.push("pakai t('cart.dialog.action') untuk teks");
  lines.push(
    tp(
      'cart.count.vouchers',
      items.length,
    ),
  );
  lines.push(t('cart.header.caption', { amount: fmtRp(total) }));
  return lines;
}

