// akun/pages/BantuanBanner0235.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanBanner0235(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.banner.label'));
  // TODO: t('akun.empty.title') belum ada terjemahan untuk mitra
  lines.push(t("akun.list.note"));
  return lines;
}

