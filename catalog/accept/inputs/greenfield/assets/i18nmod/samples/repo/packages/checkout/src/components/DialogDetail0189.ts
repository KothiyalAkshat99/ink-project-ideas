// checkout/components/DialogDetail0189.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogDetail0189(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.empty.cta'));
  lines.push("pakai t('checkout.error.caption') untuk teks");
  lines.push(t("checkout.list.cta"));
  return lines;
}

