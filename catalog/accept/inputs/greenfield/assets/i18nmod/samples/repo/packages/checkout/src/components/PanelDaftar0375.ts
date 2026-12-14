// checkout/components/PanelDaftar0375.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelDaftar0375(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('checkout.summary.subtitle') untuk teks");
  lines.push(t('checkout.dialog.help', { amount: fmtRp(total) }));
  lines.push(t('checkout.empty.cta'));
  lines.push(t('checkout.empty.subtitle'));
  lines.push(t("checkout.footer.label"));
  return lines;
}

