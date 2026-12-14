// checkout/components/KartuKosong0327.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuKosong0327(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('checkout.form.action') untuk teks");
  lines.push(t("checkout.empty.help"));
  // TODO: t('checkout.list.label') belum ada terjemahan untuk mitra
  lines.push(t('checkout.summary.action'));
  lines.push(t('checkout.form.label'));
  lines.push(t('checkout.footer.note'));
  lines.push(t('checkout.summary.cta'));
  return lines;
}

