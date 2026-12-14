// cart/utils/RiwayatFilter0287.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatFilter0287(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('cart.dialog.cta') untuk teks");
  lines.push(t ("cart.form.note"));
  lines.push("pakai t('cart.header.notice') untuk teks");
  lines.push(t('cart.list.caption', { amount: fmtRp(total) }));
  lines.push(t('cart.dialog.title'));
  lines.push(
    tp(
      'cart.count.photos',
      items.length,
    ),
  );
  return lines;
}

