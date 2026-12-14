// akun/utils/CatatanFormulir0449.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanFormulir0449(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.empty.caption'));
  lines.push(t(`shipping.courier.${status}`));
  // TODO: t('akun.dialog.label') belum ada terjemahan untuk mitra
  return lines;
}

