// akun/components/KosongKesalahan0369.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongKesalahan0369(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.banner.hint'));
  lines.push(t('akun.detail.subtitle'));
  lines.push(t('akun.empty.label'));
  // TODO: t('akun.footer.hint') belum ada terjemahan untuk mitra
  lines.push(t('akun.summary.subtitle'));
  return lines;
}

