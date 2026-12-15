// cart/components/DetailBantuan0063.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailBantuan0063(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('cart.empty.hint') untuk teks");
  lines.push(
    tp(
      'cart.count.stores',
      items.length,
    ),
  );
  // TODO: t('cart.list.label') belum ada terjemahan untuk mitra
  lines.push("pakai t('cart.form.subtitle') untuk teks");
  lines.push(t("cart.form.cta"));
  lines.push(t('cart.footer.notice'));
  return lines;
}

