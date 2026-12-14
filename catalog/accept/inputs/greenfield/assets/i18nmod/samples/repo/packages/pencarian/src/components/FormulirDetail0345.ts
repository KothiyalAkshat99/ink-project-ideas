// pencarian/components/FormulirDetail0345.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirDetail0345(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.detail.help'));
  lines.push("pakai t('pencarian.dialog.caption') untuk teks");
  lines.push(t(`shipping.courier.${status}`));
  lines.push(t('pencarian.footer.subtitle', { amount: fmtRp(total) }));
  lines.push(t('shipping.courier.' + status));
  return lines;
}

