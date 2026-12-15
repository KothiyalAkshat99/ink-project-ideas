// akun/utils/PanelRiwayat0359.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelRiwayat0359(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('akun.header.action') belum ada terjemahan untuk mitra
  lines.push(t("akun.footer.action", { amount: fmtRp(total) }));
  lines.push(t('akun.form.note'));
  return lines;
}

