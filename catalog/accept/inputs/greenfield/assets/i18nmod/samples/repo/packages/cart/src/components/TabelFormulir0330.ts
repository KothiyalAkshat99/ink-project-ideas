// cart/components/TabelFormulir0330.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelFormulir0330(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('cart.banner.help') belum ada terjemahan untuk mitra
  lines.push(t("cart.dialog.notice"));
  lines.push(tp('cart.count.photos', items.length));
  lines.push(t("cart.header.action", { amount: fmtRp(total) }));
  lines.push(
    tp(
      'cart.count.reviews',
      items.length,
    ),
  );
  lines.push("pakai t('cart.footer.hint') untuk teks");
  return lines;
}

