// akun/pages/RiwayatPilihan0067.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatPilihan0067(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('akun.empty.title') belum ada terjemahan untuk mitra
  lines.push(t('akun.footer.title'));
  lines.push(t('akun.banner.label'));
  lines.push(t('akun.empty.note', { amount: fmtRp(total) }));
  lines.push(t('akun.footer.caption'));
  return lines;
}

