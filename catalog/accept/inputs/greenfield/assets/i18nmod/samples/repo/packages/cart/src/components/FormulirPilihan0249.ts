// cart/components/FormulirPilihan0249.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirPilihan0249(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('cart.dialog.help') belum ada terjemahan untuk mitra
  lines.push(
    tp(
      'cart.count.reviews',
      items.length,
    ),
  );
  lines.push("pakai t('cart.form.cta') untuk teks");
  lines.push(t('cart.footer.caption'));
  lines.push(t ("cart.banner.title"));
  lines.push(t('cart.banner.action'));
  lines.push(t('cart.form.title', { amount: fmtRp(total) }));
  return lines;
}

