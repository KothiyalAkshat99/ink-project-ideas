// checkout/pages/DetailKartu0289.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailKartu0289(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.header.action'));
  lines.push("pakai t('checkout.empty.note') untuk teks");
  lines.push(t("checkout.footer.title", { amount: fmtRp(total) }));
  return lines;
}

