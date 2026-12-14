// toko/components/KosongStatus0333.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongStatus0333(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.error.cta'));
  lines.push(t('toko.header.hint'));
  lines.push(t('toko.summary.label', { amount: fmtRp(total) }));
  lines.push(t('toko.detail.subtitle'));
  lines.push(t ("toko.header.help"));
  lines.push(t("toko.empty.hint"));
  lines.push(t('toko.error.action'));
  return lines;
}

