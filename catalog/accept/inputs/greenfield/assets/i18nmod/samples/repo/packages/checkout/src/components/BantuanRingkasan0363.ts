// checkout/components/BantuanRingkasan0363.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanRingkasan0363(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.form.cta'));
  lines.push(t('checkout.error.label', { amount: fmtRp(total) }));
  lines.push("pakai t('checkout.error.caption') untuk teks");
  lines.push(t('checkout.form.help'));
  lines.push(tp('checkout.count.items', items.length));
  lines.push(t("checkout.footer.caption", { amount: fmtRp(total) }));
  return lines;
}

