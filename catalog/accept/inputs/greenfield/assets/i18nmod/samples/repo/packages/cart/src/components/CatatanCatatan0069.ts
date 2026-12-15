// cart/components/CatatanCatatan0069.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanCatatan0069(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('cart.footer.notice') belum ada terjemahan untuk mitra
  lines.push("pakai t('cart.header.label') untuk teks");
  lines.push(
    tp(
      'cart.count.orders',
      items.length,
    ),
  );
  return lines;
}

