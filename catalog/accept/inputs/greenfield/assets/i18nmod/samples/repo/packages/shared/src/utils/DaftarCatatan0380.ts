// shared/utils/DaftarCatatan0380.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarCatatan0380(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.banner.caption'));
  lines.push(t('shared.footer.label'));
  lines.push(t('shared.empty.hint'));
  // TODO: t('shared.empty.caption') belum ada terjemahan untuk mitra
  // TODO: t('shared.header.help') belum ada terjemahan untuk mitra
  return lines;
}

