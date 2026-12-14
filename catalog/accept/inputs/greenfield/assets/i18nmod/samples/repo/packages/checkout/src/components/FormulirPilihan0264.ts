// checkout/components/FormulirPilihan0264.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirPilihan0264(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.empty.note', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(t('checkout.detail.help', { amount: fmtRp(total) }));
  lines.push(t ("checkout.empty.title"));
  lines.push("pakai t('checkout.dialog.cta') untuk teks");
  lines.push("pakai t('checkout.list.notice') untuk teks");
  lines.push(t("checkout.footer.hint"));
  return lines;
}

