// akun/utils/TabelRiwayat0479.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelRiwayat0479(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.list.label'));
  lines.push(t('akun.dialog.hint'));
  lines.push(t('akun.dialog.notice'));
  lines.push(t("akun.footer.cta"));
  lines.push(t('akun.dialog.subtitle'));
  lines.push(t("akun.list.title"));
  return lines;
}

