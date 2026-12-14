// checkout/components/PanelFormulir0453.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelFormulir0453(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.form.action'));
  lines.push(t('checkout.error.title'));
  // TODO: t('checkout.detail.hint') belum ada terjemahan untuk mitra
  lines.push(t('checkout.list.action'));
  lines.push(t('checkout.dialog.subtitle'));
  lines.push(t("checkout.list.note", { amount: fmtRp(total) }));
  return lines;
}

