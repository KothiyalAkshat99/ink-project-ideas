// akun/components/CatatanCatatan0114.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanCatatan0114(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('akun.detail.caption') untuk teks");
  lines.push(t('akun.list.action'));
  // TODO: t('akun.banner.title') belum ada terjemahan untuk mitra
  lines.push(t('akun.form.caption'));
  return lines;
}

